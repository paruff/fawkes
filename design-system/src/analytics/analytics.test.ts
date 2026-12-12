/**
 * The event tracking library: schema, Plausible tracker and middleware (KL-19, replaces event-tracking.feature).
 * window.plausible is faked; jsdom's host is localhost, so trackers opt in with trackLocalhost.
 */
import {
  EventAction,
  EventCategory,
  PredefinedEvents,
  formatEventName,
  Event,
} from './eventSchema';
import { EventTracker, MAX_QUEUED_EVENTS } from './eventTracker';
import {
  MiddlewareChain,
  deduplicationMiddleware,
  enrichmentMiddleware,
  filterMiddleware,
  rateLimitMiddleware,
  samplingMiddleware,
} from './middleware';

type Plausible = jest.Mock<void, [string, { props?: Record<string, unknown> }?]>;

const plausible = (): Plausible => (window as unknown as { plausible: Plausible }).plausible;

const tracker = (overrides: Partial<ConstructorParameters<typeof EventTracker>[0]> = {}) =>
  new EventTracker({
    baseUrl: 'https://plausible.fawkes.idp',
    domain: 'backstage.fawkes.idp',
    trackLocalhost: true,
    ...overrides,
  });

beforeEach(() => {
  document.head.innerHTML = '';
  (window as unknown as { plausible: Plausible }).plausible = jest.fn();
  jest.spyOn(console, 'error').mockImplementation(() => undefined);
});

afterEach(() => jest.restoreAllMocks());

describe('event schema', () => {
  const events = Object.values(PredefinedEvents) as Event[];

  it('defines at least 10 categories, 20 actions and 60 predefined events', () => {
    expect(Object.values(EventCategory).length).toBeGreaterThanOrEqual(10);
    expect(Object.values(EventAction).length).toBeGreaterThanOrEqual(20);
    expect(events.length).toBeGreaterThanOrEqual(60);
  });

  it('gives every predefined event a known category and action and a label', () => {
    for (const event of events) {
      expect(Object.values(EventCategory)).toContain(event.category);
      expect(Object.values(EventAction)).toContain(event.action);
      expect(event.label).toBeTruthy();
    }
  });

  it('gives every predefined event a distinct name in Plausible', () => {
    const names = events.map(formatEventName);
    expect(new Set(names).size).toBe(names.length);
  });

  it('names events category.action.label in lowercase snake case', () => {
    expect(formatEventName({ category: 'catalog', action: 'view', label: 'Service Catalog' })).toBe(
      'catalog.view.service_catalog'
    );
  });
});

describe('Plausible tracker', () => {
  it('loads the Plausible script once, for its domain, from the Plausible server', () => {
    tracker();
    tracker();
    const scripts = document.head.querySelectorAll('script[data-domain="backstage.fawkes.idp"]');
    expect(scripts).toHaveLength(1);
    expect((scripts[0] as HTMLScriptElement).src).toBe('https://plausible.fawkes.idp/js/script.js');
    expect(tracker().getStatus().initialized).toBe(true);
  });

  it('does not track on localhost unless asked to', () => {
    const local = tracker({ trackLocalhost: false });
    local.trackPredefined(PredefinedEvents.VIEW_HOMEPAGE);
    expect(document.head.querySelector('script')).toBeNull();
    expect(plausible()).not.toHaveBeenCalled();
    expect(local.getStatus()).toEqual({ initialized: false, queueSize: 1 });
  });

  it('sends a predefined event with its label, value and properties, dropping empty ones', () => {
    tracker().trackPredefined(PredefinedEvents.SELECT_TEMPLATE, {
      template: 'java-service',
      empty: null as unknown as string, // JS callers can pass null
    });
    const [name, options] = plausible().mock.calls[0];
    expect(name).toBe(formatEventName(PredefinedEvents.SELECT_TEMPLATE as Event));
    expect(options?.props).toEqual({
      label: PredefinedEvents.SELECT_TEMPLATE.label,
      template: 'java-service',
    });
  });

  it('does not send an event without a category and action', () => {
    tracker().track({ category: 'catalog', action: '' });
    expect(plausible()).not.toHaveBeenCalled();
  });

  it('sends page views and custom events through Plausible', () => {
    const t = tracker();
    t.trackPageView('/catalog', { team: 'platform' });
    t.trackCustom('friction_log', { severity: 'high' });
    expect(plausible().mock.calls).toEqual([
      ['pageview', { props: { team: 'platform' } }],
      ['friction_log', { props: { severity: 'high' } }],
    ]);
  });

  it('sends events queued while disabled once re-enabled', () => {
    const t = tracker();
    t.setEnabled(false);
    t.trackPredefined(PredefinedEvents.VIEW_DOCS);
    t.setEnabled(true);
    expect(plausible()).toHaveBeenCalledTimes(1);
  });

  it('keeps only the newest events while disabled', () => {
    const t = tracker();
    t.setEnabled(false);
    for (let i = 0; i < MAX_QUEUED_EVENTS + 5; i++)
      t.track({ category: 'catalog', action: 'view', label: `e${i}` });
    expect(t.getStatus().queueSize).toBe(MAX_QUEUED_EVENTS);
    t.setEnabled(true);
    expect(plausible()).toHaveBeenCalledTimes(MAX_QUEUED_EVENTS);
    expect(JSON.stringify(plausible().mock.calls[0])).toContain('"e5"');
  });
});

describe('middleware', () => {
  const event: Event = { category: 'catalog', action: 'view', label: 'x' };

  it('runs in order and stops at the first middleware that drops the event', () => {
    const chain = new MiddlewareChain();
    const after = jest.fn((e: Event) => e);
    chain.use(enrichmentMiddleware({ env: 'dev' }));
    chain.use(filterMiddleware((e) => e.category !== 'catalog'));
    chain.use(after);
    expect(chain.execute(event)).toBeNull();
    expect(after).not.toHaveBeenCalled();
  });

  it('enriches events with default properties without overriding their own', () => {
    const enriched = enrichmentMiddleware({ env: 'dev', team: 'x' })({
      ...event,
      properties: { team: 'platform' },
    });
    expect(enriched?.properties).toEqual({ env: 'dev', team: 'platform' });
  });

  it('samples, rate-limits and de-duplicates', () => {
    expect(samplingMiddleware(0)(event)).toBeNull();
    expect(samplingMiddleware(1)(event)).toEqual(event);
    const limit = rateLimitMiddleware(2, 60_000);
    expect([limit(event), limit(event), limit(event)].map(Boolean)).toEqual([true, true, false]);
    const dedup = deduplicationMiddleware(60_000);
    expect([dedup(event), dedup(event)].map(Boolean)).toEqual([true, false]);
  });
});
