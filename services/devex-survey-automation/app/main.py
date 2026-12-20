"""
FastAPI application for DevEx Survey Automation Service
"""

import hmac
import html
import logging
import os
import secrets
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from typing import List, Optional
from urllib.parse import quote

from fastapi import Depends, FastAPI, Header, HTTPException, Path, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from integrations.mattermost import mattermost_client
from integrations.space_metrics import space_metrics_client
from prometheus_client import Counter, Gauge, Histogram, make_asgi_app
from sqlalchemy import and_, func, select
from sqlalchemy.exc import IntegrityError

from .config import settings
from .database import check_database_health, close_database, get_db_session, init_database
from .models import (
    NASATLXAssessment,
    PulseSurveyAggregate,
    SurveyCampaign,
    SurveyOptOut,
    SurveyRecipient,
)
from .schemas import (
    CampaignResponse,
    HealthResponse,
    NASATLXAnalytics,
    NASATLXRequest,
    NASATLXResponse,
    NASATLXSubmissionResponse,
    NASATLXTrendData,
    PulseAnalytics,
    PulseSurveyResponse,
    ResponseRateMetrics,
    SurveyDistributionRequest,
    SurveySubmissionResponse,
    TaskTypeStats,
)

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Management endpoints (distribution, campaigns, analytics, assessments) share one bearer token.
# No default: without SURVEY_ADMIN_TOKEN they refuse every request.
ADMIN_TOKEN = os.getenv("SURVEY_ADMIN_TOKEN", "")


def verify_admin_token(authorization: str | None = Header(None)) -> None:
    """Verify the bearer token on management routes; fail closed when it is not configured."""
    if not ADMIN_TOKEN:
        raise HTTPException(status_code=503, detail="SURVEY_ADMIN_TOKEN is not configured")

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or malformed Authorization header")

    if not hmac.compare_digest(authorization.removeprefix("Bearer ").encode(), ADMIN_TOKEN.encode()):
        raise HTTPException(status_code=401, detail="Invalid API token")


# Prometheus metrics
surveys_distributed = Counter("devex_survey_distributed_total", "Total surveys distributed", ["type"])
survey_responses = Counter("devex_survey_responses_total", "Total survey responses", ["type"])
response_rate_gauge = Gauge("devex_survey_response_rate", "Survey response rate", ["type"])
request_duration = Histogram("devex_survey_request_duration_seconds", "Request processing duration", ["endpoint"])
# NASA-TLX Metrics
nasa_tlx_submissions = Counter(
    "devex_nasa_tlx_submissions_total", "Total NASA-TLX assessments submitted", ["task_type"]
)
nasa_tlx_overall_workload = Gauge(
    "devex_nasa_tlx_overall_workload", "Average overall NASA-TLX workload score", ["task_type"]
)
nasa_tlx_mental_demand = Gauge("devex_nasa_tlx_mental_demand", "Average mental demand score", ["task_type"])
nasa_tlx_physical_demand = Gauge("devex_nasa_tlx_physical_demand", "Average physical demand score", ["task_type"])
nasa_tlx_temporal_demand = Gauge("devex_nasa_tlx_temporal_demand", "Average temporal demand score", ["task_type"])
nasa_tlx_effort = Gauge("devex_nasa_tlx_effort", "Average effort score", ["task_type"])
nasa_tlx_frustration = Gauge("devex_nasa_tlx_frustration", "Average frustration score", ["task_type"])
nasa_tlx_performance = Gauge(
    "devex_nasa_tlx_performance", "Average performance score (higher is better)", ["task_type"]
)


# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan"""
    # Startup
    logger.info("Starting DevEx Survey Automation Service")
    await init_database()
    logger.info("Service ready")

    yield

    # Shutdown
    await close_database()
    logger.info("Service shut down")


# Create FastAPI app
app = FastAPI(
    title="DevEx Survey Automation Service",
    description="Automated DevEx surveys with multi-channel distribution and analysis",
    version=settings.version,
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Prometheus metrics
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Check service health"""
    db_healthy = await check_database_health()

    integrations = {
        "database": db_healthy,
        "space_metrics": await space_metrics_client.check_health(),
        "mattermost": mattermost_client is not None,
    }

    status = "healthy" if all(integrations.values()) else "degraded"

    return HealthResponse(
        status=status,
        service=settings.service_name,
        version=settings.version,
        database_connected=db_healthy,
        integrations=integrations,
    )


@app.get("/", tags=["Info"])
async def root():
    """Root endpoint with service information"""
    return {
        "service": settings.service_name,
        "version": settings.version,
        "description": "DevEx Survey Automation with weekly pulse and quarterly deep-dive surveys",
        "endpoints": {
            "health": "/health",
            "distribute_survey": "POST /api/v1/survey/distribute",
            "campaigns": "GET /api/v1/survey/campaigns",
            "survey_page": "GET /survey/{token}",
            "submit_response": "POST /api/v1/survey/{token}/submit",
            "pulse_analytics": "GET /api/v1/analytics/pulse/weekly",
            "response_rate": "GET /api/v1/analytics/response-rate",
            "metrics": "/metrics",
        },
    }


@app.post("/api/v1/survey/distribute", tags=["Survey Distribution"])
async def distribute_survey(request: SurveyDistributionRequest, _: None = Depends(verify_admin_token)):
    """Distribute surveys to developers"""
    with request_duration.labels(endpoint="distribute_survey").time():
        try:
            # Determine period
            now = datetime.now(timezone.utc)
            if request.type == "pulse":
                period = f"W{now.isocalendar()[1]}"  # ISO week number
            else:  # deep_dive
                period = f"Q{(now.month - 1) // 3 + 1}"

            # Create campaign
            async with get_db_session() as session:
                # Check if campaign already exists
                existing = await session.execute(
                    select(SurveyCampaign).where(
                        and_(
                            SurveyCampaign.type == request.type,
                            SurveyCampaign.period == period,
                            SurveyCampaign.year == now.year,
                        )
                    )
                )
                if existing.scalar_one_or_none():
                    raise HTTPException(
                        status_code=400, detail=f"Campaign for {request.type} {period} {now.year} already exists"
                    )

                # Create campaign
                campaign = SurveyCampaign(type=request.type, period=period, year=now.year, started_at=now)
                session.add(campaign)
                try:
                    await session.flush()
                except IntegrityError:
                    # A parallel call won the unique (type, period, year) index.
                    raise HTTPException(
                        status_code=400, detail=f"Campaign for {request.type} {period} {now.year} already exists"
                    ) from None

                # Get recipients
                recipients_list = []
                if request.test_mode and request.test_users:
                    recipients_list = [{"email": email, "user_id": email.split("@")[0]} for email in request.test_users]
                else:
                    # In production, integrate with Backstage or user directory
                    # For now, use test users
                    recipients_list = [
                        {"email": "dev1@fawkes.idp", "user_id": "dev1"},
                        {"email": "dev2@fawkes.idp", "user_id": "dev2"},
                    ]

                # Check opt-outs
                opt_out_users = await session.execute(select(SurveyOptOut.user_id))
                opted_out = {row[0] for row in opt_out_users.fetchall()}

                # Create every recipient (and its token) first.
                recipients: list[tuple[SurveyRecipient, dict]] = []
                for recipient_info in recipients_list:
                    if recipient_info["user_id"] in opted_out:
                        logger.info(f"Skipping opted-out user: {recipient_info['user_id']}")
                        continue

                    token = secrets.token_urlsafe(32)  # pragma: allowlist secret
                    recipient = SurveyRecipient(
                        campaign_id=campaign.id,
                        user_id=recipient_info["user_id"],
                        email=recipient_info["email"],
                        token=token,
                    )
                    session.add(recipient)
                    recipients.append((recipient, recipient_info))

                # Commit the tokens before any external call: a failed DM must not roll back a
                # link that may already have been delivered, and no transaction is held while sending.
                await session.commit()

                delivered: list[SurveyRecipient] = []
                for recipient, recipient_info in recipients:
                    if mattermost_client and request.type == "pulse":
                        survey_url = f"{settings.survey_base_url}/survey/{recipient.token}"
                        success = await mattermost_client.send_pulse_survey(
                            recipient_info["email"], recipient_info["user_id"], survey_url
                        )
                    else:
                        # Would send via email or other channels
                        logger.info(f"Would send {request.type} survey to {recipient_info['email']}")
                        success = True

                    if success:
                        delivered.append(recipient)

                # Only a recipient whose message actually went out is marked sent.
                sent_at = datetime.now(timezone.utc)
                for recipient in delivered:
                    recipient.sent_at = sent_at
                sent_count = len(delivered)
                campaign.total_sent = sent_count
                await session.commit()

                # Update metrics
                surveys_distributed.labels(type=request.type).inc(sent_count)

                logger.info(f"✅ Distributed {sent_count} {request.type} surveys for {period} {now.year}")

                return {
                    "success": True,
                    "campaign_id": campaign.id,
                    "type": request.type,
                    "period": period,
                    "year": now.year,
                    "total_sent": sent_count,
                }

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error distributing surveys: {e}")
            raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/survey/campaigns", response_model=list[CampaignResponse], tags=["Survey Management"])
async def list_campaigns(
    type: str | None = Query(None, description="Filter by survey type"),
    limit: int = Query(10, ge=1, le=100),
    _: None = Depends(verify_admin_token),
):
    """List survey campaigns"""
    try:
        async with get_db_session() as session:
            query = select(SurveyCampaign).order_by(SurveyCampaign.started_at.desc()).limit(limit)
            if type:
                query = query.where(SurveyCampaign.type == type)

            result = await session.execute(query)
            campaigns = result.scalars().all()

            return [CampaignResponse.model_validate(c) for c in campaigns]

    except Exception as e:
        logger.error(f"Error listing campaigns: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/survey/campaign/{campaign_id}", response_model=CampaignResponse, tags=["Survey Management"])
async def get_campaign(campaign_id: int = Path(..., description="Campaign ID"), _: None = Depends(verify_admin_token)):
    """Get campaign details"""
    try:
        async with get_db_session() as session:
            result = await session.execute(select(SurveyCampaign).where(SurveyCampaign.id == campaign_id))
            campaign = result.scalar_one_or_none()

            if not campaign:
                raise HTTPException(status_code=404, detail="Campaign not found")

            return CampaignResponse.model_validate(campaign)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting campaign: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/survey/{token}", response_class=HTMLResponse, tags=["Survey"])
async def get_survey_page(token: str = Path(..., description="Survey token")):
    """Render survey page"""
    try:
        async with get_db_session() as session:
            result = await session.execute(select(SurveyRecipient).where(SurveyRecipient.token == token))
            recipient = result.scalar_one_or_none()

            if not recipient:
                return HTMLResponse(
                    content="""
                    <!DOCTYPE html>
                    <html>
                    <head>
                        <title>Invalid Survey</title>
                        <meta name="viewport" content="width=device-width, initial-scale=1">
                        <style>
                            body { font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto;
                                   padding: 20px; text-align: center; }
                            .error { color: #d32f2f; }
                        </style>
                    </head>
                    <body>
                        <h1 class="error">Invalid Survey Link</h1>
                        <p>This survey link is not valid.</p>
                    </body>
                    </html>
                """
                )

            if recipient.responded_at:
                return HTMLResponse(
                    content="""
                    <!DOCTYPE html>
                    <html>
                    <head>
                        <title>Already Completed</title>
                        <meta name="viewport" content="width=device-width, initial-scale=1">
                        <style>
                            body { font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto;
                                   padding: 20px; text-align: center; }
                            .success { color: #388e3c; }
                        </style>
                    </head>
                    <body>
                        <h1 class="success">Thank You!</h1>
                        <p>You have already completed this survey.</p>
                    </body>
                    </html>
                """
                )

            # Get campaign type
            result = await session.execute(select(SurveyCampaign).where(SurveyCampaign.id == recipient.campaign_id))
            campaign = result.scalar_one()

            if campaign.type == "pulse":
                return _render_pulse_survey(token)
            else:
                return _render_deep_dive_survey(token)

    except Exception as e:
        logger.error(f"Error rendering survey: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def _render_pulse_survey(token: str) -> HTMLResponse:
    """Render pulse survey HTML"""
    # token is percent-encoded before embedding in the <script> block below:
    # it's interpolated into single-quoted JS string literals, so
    # HTML-escaping alone wouldn't stop a value containing a `'` or
    # `</script>` from breaking out of that context.
    token_url = quote(token, safe="")
    return HTMLResponse(
        content=f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Weekly DevEx Pulse Survey</title>
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
                    max-width: 600px;
                    margin: 50px auto;
                    padding: 20px;
                    background-color: #f5f5f5;
                }}
                .survey-container {{
                    background: white;
                    padding: 30px;
                    border-radius: 8px;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                }}
                h1 {{
                    color: #1976d2;
                    margin-bottom: 10px;
                }}
                .subtitle {{
                    color: #666;
                    margin-bottom: 30px;
                }}
                .question {{
                    margin-bottom: 25px;
                }}
                .question-label {{
                    font-weight: 600;
                    margin-bottom: 10px;
                    display: block;
                }}
                .question-help {{
                    font-size: 14px;
                    color: #666;
                    margin-bottom: 10px;
                }}
                input[type="range"] {{
                    width: 100%;
                    height: 6px;
                }}
                .range-value {{
                    text-align: center;
                    font-size: 24px;
                    font-weight: bold;
                    color: #1976d2;
                    margin: 10px 0;
                }}
                .range-labels {{
                    display: flex;
                    justify-content: space-between;
                    font-size: 12px;
                    color: #666;
                }}
                .checkbox-group {{
                    margin: 10px 0;
                }}
                textarea {{
                    width: 100%;
                    min-height: 80px;
                    padding: 10px;
                    border: 1px solid #ddd;
                    border-radius: 4px;
                    font-family: inherit;
                    font-size: 14px;
                    resize: vertical;
                    box-sizing: border-box;
                }}
                .submit-button {{
                    background: #1976d2;
                    color: white;
                    border: none;
                    padding: 12px 30px;
                    font-size: 16px;
                    border-radius: 4px;
                    cursor: pointer;
                    width: 100%;
                    margin-top: 20px;
                }}
                .submit-button:hover {{
                    background: #1565c0;
                }}
                .submit-button:disabled {{
                    background: #ccc;
                    cursor: not-allowed;
                }}
                .error {{
                    color: #d32f2f;
                    margin-top: 10px;
                    display: none;
                }}
            </style>
        </head>
        <body>
            <div class="survey-container">
                <h1>📊 Weekly DevEx Pulse</h1>
                <p class="subtitle">Help us improve your developer experience (2 minutes)</p>

                <form id="surveyForm">
                    <div class="question">
                        <label class="question-label">How many days this week did you achieve flow state?</label>
                        <div class="question-help">Flow state = Deep focus without interruptions</div>
                        <input type="range" id="flowState" min="0" max="7" step="0.5" value="3.5">
                        <div class="range-value" id="flowStateValue">3.5 days</div>
                        <div class="range-labels">
                            <span>0 days</span>
                            <span>7 days</span>
                        </div>
                    </div>

                    <div class="question">
                        <label class="question-label">What % of time did you spend on valuable work?</label>
                        <div class="question-help">Valuable = Writing code, solving problems (not meetings, admin)</div>
                        <input type="range" id="valuableWork" min="0" max="100" step="5" value="70">
                        <div class="range-value" id="valuableWorkValue">70%</div>
                        <div class="range-labels">
                            <span>0%</span>
                            <span>100%</span>
                        </div>
                    </div>

                    <div class="question">
                        <label class="question-label">How was your cognitive load this week?</label>
                        <div class="question-help">1 = Very manageable, 5 = Overwhelming</div>
                        <input type="range" id="cognitiveLoad" min="1" max="5" step="0.5" value="3">
                        <div class="range-value" id="cognitiveLoadValue">3</div>
                        <div class="range-labels">
                            <span>1 - Manageable</span>
                            <span>5 - Overwhelming</span>
                        </div>
                    </div>

                    <div class="question">
                        <label class="question-label">Did you experience significant friction this week?</label>
                        <div class="checkbox-group">
                            <label>
                                <input type="checkbox" id="friction" />
                                Yes, I experienced friction (slow builds, broken tools, unclear docs, etc.)
                            </label>
                        </div>
                    </div>

                    <div class="question">
                        <label class="question-label">Any additional feedback? (Optional)</label>
                        <textarea id="comment" placeholder="What went well? What could be better?"></textarea>
                    </div>

                    <button type="submit" class="submit-button" id="submitButton">
                        Submit Feedback
                    </button>

                    <div class="error" id="errorMessage"></div>
                </form>
            </div>

            <script>
                // Update range value displays
                const flowState = document.getElementById('flowState');
                const flowStateValue = document.getElementById('flowStateValue');
                const valuableWork = document.getElementById('valuableWork');
                const valuableWorkValue = document.getElementById('valuableWorkValue');
                const cognitiveLoad = document.getElementById('cognitiveLoad');
                const cognitiveLoadValue = document.getElementById('cognitiveLoadValue');

                flowState.addEventListener('input', (e) => {{
                    flowStateValue.textContent = e.target.value + ' days';
                }});

                valuableWork.addEventListener('input', (e) => {{
                    valuableWorkValue.textContent = e.target.value + '%';
                }});

                cognitiveLoad.addEventListener('input', (e) => {{
                    cognitiveLoadValue.textContent = e.target.value;
                }});

                // Form submission
                document.getElementById('surveyForm').addEventListener('submit', async (e) => {{
                    e.preventDefault();

                    const submitButton = document.getElementById('submitButton');
                    const errorMessage = document.getElementById('errorMessage');

                    submitButton.disabled = true;
                    submitButton.textContent = 'Submitting...';
                    errorMessage.style.display = 'none';

                    const data = {{
                        flow_state_days: parseFloat(flowState.value),
                        valuable_work_pct: parseFloat(valuableWork.value),
                        cognitive_load: parseFloat(cognitiveLoad.value),
                        friction_incidents: document.getElementById('friction').checked,
                        comment: document.getElementById('comment').value || null
                    }};

                    try {{
                        const response = await fetch('/api/v1/survey/{token_url}/submit', {{
                            method: 'POST',
                            headers: {{
                                'Content-Type': 'application/json',
                            }},
                            body: JSON.stringify(data)
                        }});

                        if (response.ok) {{
                            window.location.href = '/survey/{token_url}/thanks';
                        }} else {{
                            const error = await response.json();
                            errorMessage.textContent = error.detail || 'Failed to submit survey';
                            errorMessage.style.display = 'block';
                            submitButton.disabled = false;
                            submitButton.textContent = 'Submit Feedback';
                        }}
                    }} catch (error) {{
                        errorMessage.textContent = 'Network error. Please try again.';
                        errorMessage.style.display = 'block';
                        submitButton.disabled = false;
                        submitButton.textContent = 'Submit Feedback';
                    }}
                }});
            </script>
        </body>
        </html>
    """
    )


def _render_deep_dive_survey(token: str) -> HTMLResponse:
    """Render deep-dive survey HTML (placeholder)"""
    token_html = html.escape(token)
    return HTMLResponse(
        content=f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Quarterly DevEx Survey</title>
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <style>
                body {{ font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; }}
            </style>
        </head>
        <body>
            <h1>Quarterly Developer Experience Survey</h1>
            <p>This comprehensive survey is integrated with the NPS service.</p>
            <p>Token: {token_html}</p>
        </body>
        </html>
    """
    )


@app.post("/api/v1/survey/{token}/submit", response_model=SurveySubmissionResponse, tags=["Survey"])
async def submit_survey(*, token: str = Path(..., description="Survey token"), response: PulseSurveyResponse):
    """Submit survey response"""
    with request_duration.labels(endpoint="submit_survey").time():
        try:
            async with get_db_session() as session:
                # Get recipient, locking the row so parallel submits cannot both pass the check
                result = await session.execute(
                    select(SurveyRecipient).where(SurveyRecipient.token == token).with_for_update()
                )
                recipient = result.scalar_one_or_none()

                if not recipient:
                    raise HTTPException(status_code=404, detail="Invalid survey token")

                if recipient.responded_at:
                    raise HTTPException(status_code=400, detail="Survey already completed")

                # Store response
                response_data = response.model_dump()
                recipient.response_data = response_data
                recipient.responded_at = datetime.now(timezone.utc)

                # Update campaign stats
                result = await session.execute(select(SurveyCampaign).where(SurveyCampaign.id == recipient.campaign_id))
                campaign = result.scalar_one()
                campaign.total_responses += 1
                if campaign.total_sent > 0:
                    campaign.response_rate = (campaign.total_responses / campaign.total_sent) * 100

                await session.commit()

                # Submit to space-metrics. The response is already saved; a failed sync is
                # reported rather than silently dropped.
                synced = await space_metrics_client.submit_pulse_survey(response_data)
                if not synced:
                    logger.error(f"Survey response {recipient.id} saved, but space-metrics sync failed")

                # Update metrics
                survey_responses.labels(type=campaign.type).inc()
                response_rate_gauge.labels(type=campaign.type).set(campaign.response_rate)

                logger.info(f"✅ Survey response submitted: {token}")

                return SurveySubmissionResponse(
                    success=True,
                    message=(
                        "Survey submitted successfully" if synced else "Survey submitted, but DevEx metrics sync failed"
                    ),
                    recipient_id=recipient.id,
                    submitted_at=recipient.responded_at,
                )

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error submitting survey: {e}")
            raise HTTPException(status_code=500, detail=str(e))


@app.get("/survey/{token}/thanks", response_class=HTMLResponse, tags=["Survey"])
async def thank_you_page(token: str = Path(..., description="Survey token")):
    """Thank you page after survey submission"""
    return HTMLResponse(
        content="""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Thank You!</title>
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <style>
                body {
                    font-family: Arial, sans-serif;
                    max-width: 600px;
                    margin: 50px auto;
                    padding: 20px;
                    text-align: center;
                    background-color: #f5f5f5;
                }
                .thank-you-container {
                    background: white;
                    padding: 50px 30px;
                    border-radius: 8px;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                }
                .success-icon {
                    font-size: 60px;
                    color: #4caf50;
                    margin-bottom: 20px;
                }
                h1 {
                    color: #1976d2;
                    margin-bottom: 20px;
                }
                p {
                    color: #666;
                    line-height: 1.6;
                }
            </style>
        </head>
        <body>
            <div class="thank-you-container">
                <div class="success-icon">✓</div>
                <h1>Thank You!</h1>
                <p>Your feedback has been submitted successfully.</p>
                <p>We appreciate you taking the time to help us improve the platform.</p>
                <p><strong>Your feedback makes a difference!</strong></p>
            </div>
        </body>
        </html>
    """
    )


@app.get("/nasa-tlx", response_class=HTMLResponse, tags=["NASA-TLX"])
async def get_nasa_tlx_page():
    """Render NASA-TLX cognitive load assessment page.

    task_type/task_id/user_id are read client-side from the URL query string
    (see script below) rather than interpolated server-side, so untrusted
    request data never flows into the rendered HTML.
    """
    return HTMLResponse(
        content="""
        <!DOCTYPE html>
        <html>
        <head>
            <title>NASA-TLX Cognitive Load Assessment</title>
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <style>
                body {
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
                    max-width: 800px;
                    margin: 30px auto;
                    padding: 20px;
                    background-color: #f5f5f5;
                }
                .assessment-container {
                    background: white;
                    padding: 40px;
                    border-radius: 8px;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                }
                h1 {
                    color: #1976d2;
                    margin-bottom: 10px;
                    font-size: 28px;
                }
                .subtitle {
                    color: #666;
                    font-size: 14px;
                    margin-bottom: 30px;
                }
                .task-info {
                    background: #e3f2fd;
                    padding: 15px;
                    border-radius: 6px;
                    margin-bottom: 30px;
                }
                .task-info strong {
                    color: #1976d2;
                }
                .dimension {
                    margin-bottom: 35px;
                }
                .dimension-label {
                    font-weight: 600;
                    color: #333;
                    margin-bottom: 8px;
                    font-size: 16px;
                }
                .dimension-description {
                    color: #666;
                    font-size: 13px;
                    margin-bottom: 12px;
                    font-style: italic;
                }
                .slider-container {
                    position: relative;
                    margin: 15px 0;
                }
                .slider {
                    -webkit-appearance: none;
                    width: 100%;
                    height: 8px;
                    border-radius: 5px;
                    background: #ddd;
                    outline: none;
                }
                .slider::-webkit-slider-thumb {
                    -webkit-appearance: none;
                    appearance: none;
                    width: 24px;
                    height: 24px;
                    border-radius: 50%;
                    background: #1976d2;
                    cursor: pointer;
                }
                .slider::-moz-range-thumb {
                    width: 24px;
                    height: 24px;
                    border-radius: 50%;
                    background: #1976d2;
                    cursor: pointer;
                    border: none;
                }
                .slider-labels {
                    display: flex;
                    justify-content: space-between;
                    font-size: 12px;
                    color: #666;
                    margin-top: 5px;
                }
                .slider-value {
                    text-align: center;
                    font-weight: 600;
                    color: #1976d2;
                    font-size: 18px;
                    margin-top: 5px;
                }
                .form-group {
                    margin-bottom: 20px;
                }
                .form-group label {
                    display: block;
                    font-weight: 600;
                    color: #333;
                    margin-bottom: 8px;
                }
                .form-group input, .form-group textarea {
                    width: 100%;
                    padding: 10px;
                    border: 1px solid #ddd;
                    border-radius: 4px;
                    font-size: 14px;
                    box-sizing: border-box;
                }
                textarea {
                    resize: vertical;
                    min-height: 80px;
                }
                .submit-button {
                    width: 100%;
                    padding: 15px;
                    background: #1976d2;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    font-size: 16px;
                    font-weight: 600;
                    cursor: pointer;
                    transition: background 0.3s;
                }
                .submit-button:hover {
                    background: #1565c0;
                }
                .submit-button:disabled {
                    background: #ccc;
                    cursor: not-allowed;
                }
                .error-message {
                    display: none;
                    background: #ffebee;
                    color: #c62828;
                    padding: 12px;
                    border-radius: 4px;
                    margin-top: 15px;
                }
                .success-message {
                    display: none;
                    background: #e8f5e9;
                    color: #2e7d32;
                    padding: 12px;
                    border-radius: 4px;
                    margin-top: 15px;
                    text-align: center;
                }
                .info-box {
                    background: #fff3e0;
                    padding: 15px;
                    border-radius: 6px;
                    margin-bottom: 25px;
                    border-left: 4px solid #ff9800;
                }
                .info-box p {
                    margin: 5px 0;
                    font-size: 13px;
                    color: #666;
                }
            </style>
        </head>
        <body>
            <div class="assessment-container">
                <h1>🧠 NASA-TLX Cognitive Load Assessment</h1>
                <p class="subtitle">Help us understand your experience with platform tasks</p>

                <div class="task-info" id="pageContext">
                    <p><strong>Task Type:</strong> <span id="taskTypeDisplay"></span></p>
                    <p id="taskIdRow" style="display: none;"><strong>Task ID:</strong> <span id="taskIdDisplay"></span></p>
                </div>

                <div class="info-box">
                    <p><strong>About this assessment:</strong></p>
                    <p>Rate each dimension on a scale from 0 (Low) to 100 (High). This helps us identify areas where we can reduce cognitive load and improve your experience.</p>
                </div>

                <form id="nasaTlxForm">
                    <!-- Mental Demand -->
                    <div class="dimension">
                        <div class="dimension-label">Mental Demand</div>
                        <div class="dimension-description">How mentally demanding was the task?</div>
                        <div class="slider-container">
                            <input type="range" min="0" max="100" value="50" class="slider" id="mentalDemand">
                            <div class="slider-labels">
                                <span>Low</span>
                                <span>High</span>
                            </div>
                            <div class="slider-value" id="mentalDemandValue">50</div>
                        </div>
                    </div>

                    <!-- Physical Demand -->
                    <div class="dimension">
                        <div class="dimension-label">Physical Demand</div>
                        <div class="dimension-description">How physically demanding was the task? (e.g., typing, clicking, scrolling)</div>
                        <div class="slider-container">
                            <input type="range" min="0" max="100" value="25" class="slider" id="physicalDemand">
                            <div class="slider-labels">
                                <span>Low</span>
                                <span>High</span>
                            </div>
                            <div class="slider-value" id="physicalDemandValue">25</div>
                        </div>
                    </div>

                    <!-- Temporal Demand -->
                    <div class="dimension">
                        <div class="dimension-label">Temporal Demand</div>
                        <div class="dimension-description">How hurried or rushed was the pace of the task?</div>
                        <div class="slider-container">
                            <input type="range" min="0" max="100" value="50" class="slider" id="temporalDemand">
                            <div class="slider-labels">
                                <span>Low</span>
                                <span>High</span>
                            </div>
                            <div class="slider-value" id="temporalDemandValue">50</div>
                        </div>
                    </div>

                    <!-- Performance -->
                    <div class="dimension">
                        <div class="dimension-label">Performance</div>
                        <div class="dimension-description">How successful were you in accomplishing what you were asked to do?</div>
                        <div class="slider-container">
                            <input type="range" min="0" max="100" value="80" class="slider" id="performance">
                            <div class="slider-labels">
                                <span>Failed</span>
                                <span>Perfect</span>
                            </div>
                            <div class="slider-value" id="performanceValue">80</div>
                        </div>
                    </div>

                    <!-- Effort -->
                    <div class="dimension">
                        <div class="dimension-label">Effort</div>
                        <div class="dimension-description">How hard did you have to work to accomplish your level of performance?</div>
                        <div class="slider-container">
                            <input type="range" min="0" max="100" value="50" class="slider" id="effort">
                            <div class="slider-labels">
                                <span>Low</span>
                                <span>High</span>
                            </div>
                            <div class="slider-value" id="effortValue">50</div>
                        </div>
                    </div>

                    <!-- Frustration -->
                    <div class="dimension">
                        <div class="dimension-label">Frustration</div>
                        <div class="dimension-description">How insecure, discouraged, irritated, stressed, and annoyed were you?</div>
                        <div class="slider-container">
                            <input type="range" min="0" max="100" value="30" class="slider" id="frustration">
                            <div class="slider-labels">
                                <span>Low</span>
                                <span>High</span>
                            </div>
                            <div class="slider-value" id="frustrationValue">30</div>
                        </div>
                    </div>

                    <!-- Duration -->
                    <div class="form-group">
                        <label for="duration">How long did the task take? (minutes, optional)</label>
                        <input type="number" id="duration" name="duration" min="0" max="999" placeholder="e.g., 15">
                    </div>

                    <!-- Comment -->
                    <div class="form-group">
                        <label for="comment">Additional comments (optional)</label>
                        <textarea id="comment" name="comment" placeholder="Share any thoughts about what made this task easy or difficult..."></textarea>
                    </div>

                    <button type="submit" class="submit-button" id="submitButton">Submit Assessment</button>

                    <div class="error-message" id="errorMessage"></div>
                    <div class="success-message" id="successMessage">
                        ✓ Assessment submitted successfully! Thank you for your feedback.
                    </div>
                </form>
            </div>

            <script>
                // Task/user context comes from the URL query string, read entirely
                // client-side so the server never reflects request data into the
                // rendered HTML (avoids reflected-XSS sinks server-side).
                const params = new URLSearchParams(window.location.search);
                const pageContext = {
                    taskType: params.get('task_type') || 'general',
                    taskId: params.get('task_id') || null,
                    userId: params.get('user_id') || 'anonymous'
                };
                document.getElementById('taskTypeDisplay').textContent = pageContext.taskType;
                if (pageContext.taskId) {
                    document.getElementById('taskIdDisplay').textContent = pageContext.taskId;
                    document.getElementById('taskIdRow').style.display = 'block';
                }

                // Update slider values
                const sliders = [
                    {'id': 'mentalDemand', 'valueId': 'mentalDemandValue'},
                    {'id': 'physicalDemand', 'valueId': 'physicalDemandValue'},
                    {'id': 'temporalDemand', 'valueId': 'temporalDemandValue'},
                    {'id': 'performance', 'valueId': 'performanceValue'},
                    {'id': 'effort', 'valueId': 'effortValue'},
                    {'id': 'frustration', 'valueId': 'frustrationValue'}
                ];

                sliders.forEach(slider => {
                    const input = document.getElementById(slider.id);
                    const value = document.getElementById(slider.valueId);

                    input.addEventListener('input', (e) => {
                        value.textContent = e.target.value;
                    });
                });

                // Handle form submission
                document.getElementById('nasaTlxForm').addEventListener('submit', async (e) => {
                    e.preventDefault();

                    const submitButton = document.getElementById('submitButton');
                    const errorMessage = document.getElementById('errorMessage');
                    const successMessage = document.getElementById('successMessage');

                    submitButton.disabled = true;
                    submitButton.textContent = 'Submitting...';
                    errorMessage.style.display = 'none';
                    successMessage.style.display = 'none';

                    const data = {
                        task_type: pageContext.taskType,
                        task_id: pageContext.taskId || null,
                        mental_demand: parseFloat(document.getElementById('mentalDemand').value),
                        physical_demand: parseFloat(document.getElementById('physicalDemand').value),
                        temporal_demand: parseFloat(document.getElementById('temporalDemand').value),
                        performance: parseFloat(document.getElementById('performance').value),
                        effort: parseFloat(document.getElementById('effort').value),
                        frustration: parseFloat(document.getElementById('frustration').value),
                        duration_minutes: parseInt(document.getElementById('duration').value) || null,
                        comment: document.getElementById('comment').value || null
                    };

                    try {
                        const response = await fetch('/api/v1/nasa-tlx/submit?user_id=' + encodeURIComponent(pageContext.userId), {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json'
                            },
                            body: JSON.stringify(data)
                        });

                        const result = await response.json();

                        if (response.ok) {
                            successMessage.textContent = `✓ Assessment submitted successfully! Overall workload: ${result.overall_workload.toFixed(1)}/100`;
                            successMessage.style.display = 'block';
                            document.getElementById('nasaTlxForm').reset();
                            // Reset slider values
                            sliders.forEach(slider => {
                                document.getElementById(slider.valueId).textContent = document.getElementById(slider.id).value;
                            });
                        } else {
                            errorMessage.textContent = result.detail || 'Failed to submit assessment';
                            errorMessage.style.display = 'block';
                            submitButton.disabled = false;
                            submitButton.textContent = 'Submit Assessment';
                        }
                    } catch (error) {
                        errorMessage.textContent = 'Network error. Please try again.';
                        errorMessage.style.display = 'block';
                        submitButton.disabled = false;
                        submitButton.textContent = 'Submit Assessment';
                    }
                });
            </script>
        </body>
        </html>
    """
    )


@app.get("/api/v1/analytics/pulse/weekly", response_model=list[PulseAnalytics], tags=["Analytics"])
async def get_pulse_weekly_analytics(
    weeks: int = Query(12, ge=1, le=52, description="Number of weeks to retrieve"),
    _: None = Depends(verify_admin_token),
):
    """Get weekly pulse survey analytics"""
    try:
        async with get_db_session() as session:
            result = await session.execute(
                select(PulseSurveyAggregate)
                .order_by(PulseSurveyAggregate.year.desc(), PulseSurveyAggregate.week.desc())
                .limit(weeks)
            )
            aggregates = result.scalars().all()

            return [PulseAnalytics.model_validate(a) for a in aggregates]

    except Exception as e:
        logger.error(f"Error getting pulse analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/analytics/response-rate", response_model=list[ResponseRateMetrics], tags=["Analytics"])
async def get_response_rate_metrics(_: None = Depends(verify_admin_token)):
    """Get response rate metrics for all survey types"""
    try:
        async with get_db_session() as session:
            # Get latest campaigns by type
            result = await session.execute(
                select(SurveyCampaign).order_by(SurveyCampaign.type, SurveyCampaign.started_at.desc())
            )
            campaigns = result.scalars().all()

            metrics = []
            seen_types = set()

            for campaign in campaigns:
                if campaign.type in seen_types:
                    continue
                seen_types.add(campaign.type)

                target_rate = 60.0 if campaign.type == "pulse" else 40.0
                status = "above_target" if campaign.response_rate >= target_rate else "below_target"

                metrics.append(
                    ResponseRateMetrics(
                        survey_type=campaign.type,
                        period=f"{campaign.period} {campaign.year}",
                        total_sent=campaign.total_sent,
                        total_responses=campaign.total_responses,
                        response_rate=campaign.response_rate,
                        target_rate=target_rate,
                        status=status,
                    )
                )

            return metrics

    except Exception as e:
        logger.error(f"Error getting response rate metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# NASA-TLX Cognitive Load Assessment Endpoints
# ============================================================================


@app.post("/api/v1/nasa-tlx/submit", response_model=NASATLXSubmissionResponse, tags=["NASA-TLX"])
async def submit_nasa_tlx(assessment: NASATLXRequest, user_id: str = Query(..., description="User identifier")):
    """Submit a NASA-TLX cognitive load assessment after completing a platform task"""
    with request_duration.labels(endpoint="submit_nasa_tlx").time():
        try:
            async with get_db_session() as session:
                # Calculate overall workload (average of all dimensions)
                overall_workload = (
                    assessment.mental_demand
                    + assessment.physical_demand
                    + assessment.temporal_demand
                    + (100 - assessment.performance)
                    + assessment.effort  # Invert performance (higher is better)
                    + assessment.frustration
                ) / 6.0

                # Create assessment record
                tlx_assessment = NASATLXAssessment(
                    user_id=user_id,
                    task_type=assessment.task_type,
                    task_id=assessment.task_id,
                    mental_demand=assessment.mental_demand,
                    physical_demand=assessment.physical_demand,
                    temporal_demand=assessment.temporal_demand,
                    performance=assessment.performance,
                    effort=assessment.effort,
                    frustration=assessment.frustration,
                    overall_workload=overall_workload,
                    duration_minutes=assessment.duration_minutes,
                    comment=assessment.comment,
                    platform_version=settings.version,
                )

                session.add(tlx_assessment)
                await session.commit()
                await session.refresh(tlx_assessment)

                # Update Prometheus metrics
                survey_responses.labels(type="nasa_tlx").inc()
                nasa_tlx_submissions.labels(task_type=assessment.task_type).inc()
                # The gauges are the average per task type, over every stored assessment
                gauges = {
                    nasa_tlx_overall_workload: NASATLXAssessment.overall_workload,
                    nasa_tlx_mental_demand: NASATLXAssessment.mental_demand,
                    nasa_tlx_physical_demand: NASATLXAssessment.physical_demand,
                    nasa_tlx_temporal_demand: NASATLXAssessment.temporal_demand,
                    nasa_tlx_effort: NASATLXAssessment.effort,
                    nasa_tlx_frustration: NASATLXAssessment.frustration,
                    nasa_tlx_performance: NASATLXAssessment.performance,
                }
                averages = (
                    await session.execute(
                        select(*(func.avg(column) for column in gauges.values())).where(
                            NASATLXAssessment.task_type == assessment.task_type
                        )
                    )
                ).one()
                for gauge, average in zip(gauges, averages, strict=True):
                    gauge.labels(task_type=assessment.task_type).set(float(average))

                logger.info(
                    f"✅ NASA-TLX assessment submitted by {user_id} for task {assessment.task_type} (workload: {overall_workload:.1f})"
                )

                return NASATLXSubmissionResponse(
                    success=True,
                    message="NASA-TLX assessment submitted successfully",
                    assessment_id=tlx_assessment.id,
                    overall_workload=overall_workload,
                    submitted_at=tlx_assessment.submitted_at,
                )

        except Exception as e:
            logger.error(f"Error submitting NASA-TLX assessment: {e}")
            raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/nasa-tlx/assessments", response_model=list[NASATLXResponse], tags=["NASA-TLX"])
async def get_nasa_tlx_assessments(
    task_type: str | None = Query(None, description="Filter by task type"),
    limit: int = Query(50, ge=1, le=500, description="Number of assessments to return"),
    _: None = Depends(verify_admin_token),
):
    """Get NASA-TLX assessments with optional filtering"""
    try:
        async with get_db_session() as session:
            query = select(NASATLXAssessment).order_by(NASATLXAssessment.submitted_at.desc()).limit(limit)

            if task_type:
                query = query.where(NASATLXAssessment.task_type == task_type)

            result = await session.execute(query)
            assessments = result.scalars().all()

            return [NASATLXResponse.model_validate(a) for a in assessments]

    except Exception as e:
        logger.error(f"Error getting NASA-TLX assessments: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def _nasa_tlx_groups(session, weeks: int, task_type: str | None = None):
    """One GROUP BY over assessments, per task type and ISO week, inside the last N weeks."""
    iso_year = func.extract("isoyear", NASATLXAssessment.submitted_at)
    iso_week = func.extract("week", NASATLXAssessment.submitted_at)
    query = (
        select(
            NASATLXAssessment.task_type,
            iso_year.label("year"),
            iso_week.label("week"),
            func.avg(NASATLXAssessment.mental_demand),
            func.avg(NASATLXAssessment.physical_demand),
            func.avg(NASATLXAssessment.temporal_demand),
            func.avg(NASATLXAssessment.performance),
            func.avg(NASATLXAssessment.effort),
            func.avg(NASATLXAssessment.frustration),
            func.avg(NASATLXAssessment.overall_workload),
            func.count(NASATLXAssessment.id),
        )
        .where(NASATLXAssessment.submitted_at >= datetime.now(timezone.utc) - timedelta(weeks=weeks))
        .group_by(NASATLXAssessment.task_type, iso_year, iso_week)
        .order_by(NASATLXAssessment.task_type, iso_year, iso_week)
    )
    if task_type:
        query = query.where(NASATLXAssessment.task_type == task_type)
    return (await session.execute(query)).all()


@app.get("/api/v1/nasa-tlx/analytics", response_model=list[NASATLXAnalytics], tags=["NASA-TLX"])
async def get_nasa_tlx_analytics(
    task_type: str | None = Query(None, description="Filter by task type"),
    weeks: int = Query(4, ge=1, le=52, description="Number of weeks to analyze"),
    _: None = Depends(verify_admin_token),
):
    """Get aggregated NASA-TLX analytics"""
    try:
        async with get_db_session() as session:
            rows = await _nasa_tlx_groups(session, weeks, task_type)
            return [
                NASATLXAnalytics(
                    task_type=row[0],
                    year=int(row[1]),
                    week=int(row[2]),
                    avg_mental_demand=float(row[3] or 0.0),
                    avg_physical_demand=float(row[4] or 0.0),
                    avg_temporal_demand=float(row[5] or 0.0),
                    avg_performance=float(row[6] or 0.0),
                    avg_effort=float(row[7] or 0.0),
                    avg_frustration=float(row[8] or 0.0),
                    avg_overall_workload=float(row[9] or 0.0),
                    response_count=int(row[10]),
                )
                for row in rows
            ]

    except Exception as e:
        logger.error(f"Error getting NASA-TLX analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/nasa-tlx/trends", response_model=list[NASATLXTrendData], tags=["NASA-TLX"])
async def get_nasa_tlx_trends(
    weeks: int = Query(12, ge=1, le=52, description="Number of weeks to analyze"),
    _: None = Depends(verify_admin_token),
):
    """Get NASA-TLX trends by task type over time"""
    try:
        async with get_db_session() as session:
            by_type: dict[str, list] = {}
            for row in await _nasa_tlx_groups(session, weeks):
                by_type.setdefault(row[0], []).append(row)
            return [
                NASATLXTrendData(
                    task_type=task_type,
                    weeks=[int(row[2]) for row in rows],
                    mental_demand_trend=[float(row[3] or 0.0) for row in rows],
                    physical_demand_trend=[float(row[4] or 0.0) for row in rows],
                    temporal_demand_trend=[float(row[5] or 0.0) for row in rows],
                    performance_trend=[float(row[6] or 0.0) for row in rows],
                    effort_trend=[float(row[7] or 0.0) for row in rows],
                    frustration_trend=[float(row[8] or 0.0) for row in rows],
                    overall_workload_trend=[float(row[9] or 0.0) for row in rows],
                    response_counts=[int(row[10]) for row in rows],
                )
                for task_type, rows in by_type.items()
            ]

    except Exception as e:
        logger.error(f"Error getting NASA-TLX trends: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/nasa-tlx/task-types", response_model=list[TaskTypeStats], tags=["NASA-TLX"])
async def get_task_type_stats(_: None = Depends(verify_admin_token)):
    """Get statistics grouped by task type"""
    try:
        async with get_db_session() as session:
            result = await session.execute(
                select(
                    NASATLXAssessment.task_type,
                    func.count(NASATLXAssessment.id).label("total"),
                    func.avg(NASATLXAssessment.overall_workload).label("avg_workload"),
                    func.avg(NASATLXAssessment.duration_minutes).label("avg_duration"),
                    func.avg(NASATLXAssessment.mental_demand).label("mental"),
                    func.avg(NASATLXAssessment.physical_demand).label("physical"),
                    func.avg(NASATLXAssessment.temporal_demand).label("temporal"),
                    func.avg(NASATLXAssessment.effort).label("effort"),
                    func.avg(NASATLXAssessment.frustration).label("frustration"),
                ).group_by(NASATLXAssessment.task_type)
            )

            stats = []
            for row in result:
                avg_workload = float(row.avg_workload or 0.0)
                dimensions = {
                    "mental_demand": float(row.mental or 0.0),
                    "physical_demand": float(row.physical or 0.0),
                    "temporal_demand": float(row.temporal or 0.0),
                    "effort": float(row.effort or 0.0),
                    "frustration": float(row.frustration or 0.0),
                }
                most_demanding = max(dimensions, key=lambda name: dimensions[name])

                if avg_workload < 40:
                    health_status = "healthy"
                elif avg_workload < 60:
                    health_status = "warning"
                else:
                    health_status = "critical"

                stats.append(
                    TaskTypeStats(
                        task_type=row.task_type,
                        total_assessments=row.total,
                        avg_workload=avg_workload,
                        avg_duration_minutes=float(row.avg_duration) if row.avg_duration else None,
                        most_demanding_dimension=most_demanding,
                        health_status=health_status,
                    )
                )

            return stats

    except Exception as e:
        logger.error(f"Error getting task type stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))
