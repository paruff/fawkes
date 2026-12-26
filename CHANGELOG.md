# Changelog

All notable changes to the Fawkes platform will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.4.4](https://github.com/uFawkes/fawkes/compare/v0.4.3...v0.4.4) (2026-12-26)


### Added

* **backstage:** run the signed image with Dex sign-in ([#3463](https://github.com/uFawkes/fawkes/issues/3463)) ([#3790](https://github.com/uFawkes/fawkes/issues/3790)) ([352de52](https://github.com/uFawkes/fawkes/commit/352de5297472ad8659191892b3561bbcde67cb7e))
* **golden-path:** set hosts and TLS from configuration ([#3738](https://github.com/uFawkes/fawkes/issues/3738)) ([#3799](https://github.com/uFawkes/fawkes/issues/3799)) ([89662ad](https://github.com/uFawkes/fawkes/commit/89662ad925ecfd88da1c2a651d6195aae617af8a))
* **metrics:** report rework per skill in weekly-metrics.sh ([#3061](https://github.com/uFawkes/fawkes/issues/3061)) ([#3798](https://github.com/uFawkes/fawkes/issues/3798)) ([bd2809b](https://github.com/uFawkes/fawkes/commit/bd2809bad4a84ca3a25aae5aebbdb5f7c29d2aa0))
* **monitoring:** alert when Backstage runs on an old Postgres CA ([#3722](https://github.com/uFawkes/fawkes/issues/3722)) ([#3793](https://github.com/uFawkes/fawkes/issues/3793)) ([e563afe](https://github.com/uFawkes/fawkes/commit/e563afedfa44d00cbf29d3712530fa86e67e3a5c))
* **secrets:** give fawkes a read-only ghcr pull secret ([#3463](https://github.com/uFawkes/fawkes/issues/3463)) ([#3789](https://github.com/uFawkes/fawkes/issues/3789)) ([3e887d4](https://github.com/uFawkes/fawkes/commit/3e887d45d77ef7bebc10d46e4dc32e594b5a2939))


### Fixed

* **dora:** fawkes-on-fawkes metrics use uFawkes/fawkes ([#3726](https://github.com/uFawkes/fawkes/issues/3726)) ([#3778](https://github.com/uFawkes/fawkes/issues/3778)) ([4d55261](https://github.com/uFawkes/fawkes/commit/4d55261337b51fa576f89548b83232bd2a74aa2f))
* **scripts:** create-backup-store.sh refuses the wrong cluster ([#3700](https://github.com/uFawkes/fawkes/issues/3700)) ([#3797](https://github.com/uFawkes/fawkes/issues/3797)) ([8c8309d](https://github.com/uFawkes/fawkes/commit/8c8309d9ceb8a26f712d2eaea9694c8a2ec8a3e0))
* **skills:** skill lint runs on Python 3.9 ([#3176](https://github.com/uFawkes/fawkes/issues/3176)) ([#3777](https://github.com/uFawkes/fawkes/issues/3777)) ([b68f39f](https://github.com/uFawkes/fawkes/commit/b68f39ffd77285ebc1f396ca9a3e8e7c7386187e))


### Docs

* **config:** field table for fawkes.config.yaml, gaps marked ([#3077](https://github.com/uFawkes/fawkes/issues/3077)) ([#3780](https://github.com/uFawkes/fawkes/issues/3780)) ([2f7d768](https://github.com/uFawkes/fawkes/commit/2f7d768284189de9139c133f9df85dd1fbe512d8))
* **golden-path:** plan hostnames and TLS from configuration ([#3738](https://github.com/uFawkes/fawkes/issues/3738)) ([#3796](https://github.com/uFawkes/fawkes/issues/3796)) ([994bd8d](https://github.com/uFawkes/fawkes/commit/994bd8df28ed097d1e00f247b3acfdb3fdc0080c))
* **ingress:** point the Azure guides at the Application's values ([#2854](https://github.com/uFawkes/fawkes/issues/2854)) ([#3788](https://github.com/uFawkes/fawkes/issues/3788)) ([0d36e05](https://github.com/uFawkes/fawkes/commit/0d36e055ad4fc8abc75c5fd64e4e41e7e2d25e78))
* **rbac:** create the verifier account on k3s-lan ([#3416](https://github.com/uFawkes/fawkes/issues/3416)) ([#3779](https://github.com/uFawkes/fawkes/issues/3779)) ([e93ef70](https://github.com/uFawkes/fawkes/commit/e93ef708774a04c9b8fc4006f679b3deabf93795))
* **skills:** graduate health-monitoring and drift-detection ([#3772](https://github.com/uFawkes/fawkes/issues/3772)) ([#3775](https://github.com/uFawkes/fawkes/issues/3775)) ([adfa7b9](https://github.com/uFawkes/fawkes/commit/adfa7b90be66aadf64c8288d7ecdd12c35226d59))
* **skills:** graduate the incident-correlation family ([#3773](https://github.com/uFawkes/fawkes/issues/3773)) ([#3783](https://github.com/uFawkes/fawkes/issues/3783)) ([f1175e5](https://github.com/uFawkes/fawkes/commit/f1175e5ffd5148715c3b2f14d36445b82adc4d13))
* **verifier:** set the runbook's secret on uFawkes/fawkes ([#3416](https://github.com/uFawkes/fawkes/issues/3416)) ([#3787](https://github.com/uFawkes/fawkes/issues/3787)) ([237e0ff](https://github.com/uFawkes/fawkes/commit/237e0fff8bf2975dee4ca7fe6cc3bb8618d89cf4))


### Chores

* **design-system:** move to ESLint 10 and typescript-eslint 8 ([#3373](https://github.com/uFawkes/fawkes/issues/3373)) ([#3801](https://github.com/uFawkes/fawkes/issues/3801)) ([24485bb](https://github.com/uFawkes/fawkes/commit/24485bb698e3b0bfc4a134d354973127271871cd))
* **ingress:** remove the unused Azure Helm values ([#2854](https://github.com/uFawkes/fawkes/issues/2854)) ([#3781](https://github.com/uFawkes/fawkes/issues/3781)) ([e21ca71](https://github.com/uFawkes/fawkes/commit/e21ca7196827916cda19584ee87b16e2a10bfe42))
* **ingress:** remove the unused Azure validation script ([#2854](https://github.com/uFawkes/fawkes/issues/2854)) ([#3785](https://github.com/uFawkes/fawkes/issues/3785)) ([040ed9e](https://github.com/uFawkes/fawkes/commit/040ed9e2987cf6088fbf5571e0b1908cb9e0a1e2))
* **tekton:** Paketo builder 0.0.255, drop x/net acceptances ([#3220](https://github.com/uFawkes/fawkes/issues/3220)) ([#3776](https://github.com/uFawkes/fawkes/issues/3776)) ([a4f0998](https://github.com/uFawkes/fawkes/commit/a4f09983a66266d3ef30aa961b5aed733ce92806))
* **trivy:** accept KSV-0113 on the Dex test users Role ([#3754](https://github.com/uFawkes/fawkes/issues/3754)) ([#3774](https://github.com/uFawkes/fawkes/issues/3774)) ([ca66d1e](https://github.com/uFawkes/fawkes/commit/ca66d1e060a227c4dfff7b13397652f96ba78656))

## [0.4.3](https://github.com/uFawkes/fawkes/compare/v0.4.2...v0.4.3) (2026-12-26)


### Fixed

* **journeys:** ask Argo CD for HTML when signing in ([#3416](https://github.com/uFawkes/fawkes/issues/3416)) ([#3765](https://github.com/uFawkes/fawkes/issues/3765)) ([69543b4](https://github.com/uFawkes/fawkes/commit/69543b409e346e219da20d107a19a049de0f61b5))
* **journeys:** run the DORA dashboard step, not skip it ([#3416](https://github.com/uFawkes/fawkes/issues/3416)) ([#3768](https://github.com/uFawkes/fawkes/issues/3768)) ([55859fd](https://github.com/uFawkes/fawkes/commit/55859fd73631ed79859d25a136419459b9a05f45))


### Chores

* **dora-metrics:** update image tag to 89922f7 ([#3763](https://github.com/uFawkes/fawkes/issues/3763)) ([186f926](https://github.com/uFawkes/fawkes/commit/186f9261533f935640dc0c67d54cb1c1d7e6e291))
* **smart-alerting:** update image tag to 89922f7 ([#3764](https://github.com/uFawkes/fawkes/issues/3764)) ([cf98f3e](https://github.com/uFawkes/fawkes/commit/cf98f3e3cec3c777d945a1c892377bc5c2a43a8d))
* **space-metrics:** update image tag to 89922f7 ([#3762](https://github.com/uFawkes/fawkes/issues/3762)) ([ddaf4bf](https://github.com/uFawkes/fawkes/commit/ddaf4bf51c2552de035edfb317d173a21927ff17))

## [0.4.2](https://github.com/uFawkes/fawkes/compare/v0.4.1...v0.4.2) (2026-12-26)


### Added

* **aks:** drop the amd64-only default backend and Sonar image ([#3758](https://github.com/uFawkes/fawkes/issues/3758)) ([c687581](https://github.com/uFawkes/fawkes/commit/c6875817fa57b7c53969d6284db030ef5786643a))
* **dex:** add a Backstage client to Argo CD's Dex on AKS ([#3463](https://github.com/uFawkes/fawkes/issues/3463)) ([#3711](https://github.com/uFawkes/fawkes/issues/3711)) ([6a5c8ea](https://github.com/uFawkes/fawkes/commit/6a5c8eaa52e181a9c455316c36316ba5fc8cf90b))
* **grafana:** recovery time and reliability panels, rework apart ([#3033](https://github.com/uFawkes/fawkes/issues/3033)) ([#3715](https://github.com/uFawkes/fawkes/issues/3715)) ([931921d](https://github.com/uFawkes/fawkes/commit/931921dd592411a85685823c8e70ce3b90481cdb))
* **ingress:** redirect to HTTPS and send HSTS by default ([#2854](https://github.com/uFawkes/fawkes/issues/2854)) ([#3750](https://github.com/uFawkes/fawkes/issues/3750)) ([c8c5254](https://github.com/uFawkes/fawkes/commit/c8c525420216349f2926bd7a82485aa51af83f7e))
* **rbac:** verifier may read the Dex test users Secret ([#3416](https://github.com/uFawkes/fawkes/issues/3416)) ([#3754](https://github.com/uFawkes/fawkes/issues/3754)) ([0356f7b](https://github.com/uFawkes/fawkes/commit/0356f7b09297da677060652b9c0909d67a5597df))
* **scripts:** identify a stored GitHub token without printing it ([#2980](https://github.com/uFawkes/fawkes/issues/2980)) ([#3751](https://github.com/uFawkes/fawkes/issues/3751)) ([0ea77ef](https://github.com/uFawkes/fawkes/commit/0ea77ef8a8f35d035c1ff6bd0254d41ff7cc7c2a))
* **scripts:** print the Skills-Used trailer from a transcript ([#3060](https://github.com/uFawkes/fawkes/issues/3060)) ([#3708](https://github.com/uFawkes/fawkes/issues/3708)) ([116b010](https://github.com/uFawkes/fawkes/commit/116b010408faf188a4eb7334f43927a1f346f009))
* **secrets:** store Backstage's Dex and session secrets ([#3463](https://github.com/uFawkes/fawkes/issues/3463)) ([#3710](https://github.com/uFawkes/fawkes/issues/3710)) ([1982f34](https://github.com/uFawkes/fawkes/commit/1982f34e441a69574f276941ab65d40517547866))


### Fixed

* **backstage:** verify TLS on the Postgres connection ([#2824](https://github.com/uFawkes/fawkes/issues/2824)) ([#3712](https://github.com/uFawkes/fawkes/issues/3712)) ([f97eb32](https://github.com/uFawkes/fawkes/commit/f97eb32b2b4b76f0d56f00c8402365082289038c))
* **ci:** start the GitOps bump branch from current main ([#3668](https://github.com/uFawkes/fawkes/issues/3668)) ([#3701](https://github.com/uFawkes/fawkes/issues/3701)) ([414f1c3](https://github.com/uFawkes/fawkes/commit/414f1c31dc8bf4d705b53fd7ee2fb70f14ac1a2c))
* **dora:** keep one incident open when alert labels change ([#3724](https://github.com/uFawkes/fawkes/issues/3724)) ([#3727](https://github.com/uFawkes/fawkes/issues/3727)) ([40baebc](https://github.com/uFawkes/fawkes/commit/40baebc4e4e02c78e4601d00c4cd92a5f760589e))
* **dora:** measure availability per backend service ([#3725](https://github.com/uFawkes/fawkes/issues/3725)) ([#3729](https://github.com/uFawkes/fawkes/issues/3729)) ([a830bf5](https://github.com/uFawkes/fawkes/commit/a830bf572149eedd9beac20f6acf1b77898e083b))
* **nightly:** find nightly-red issues by author, not label ([#3419](https://github.com/uFawkes/fawkes/issues/3419)) ([#3755](https://github.com/uFawkes/fawkes/issues/3755)) ([9e12262](https://github.com/uFawkes/fawkes/commit/9e12262bee7da8c86f1879e638401f6cffecf487))
* **observability:** say that the lead time panels show pipeline run time ([#3719](https://github.com/uFawkes/fawkes/issues/3719)) ([9d46102](https://github.com/uFawkes/fawkes/commit/9d461027aa5fda65ea8573c8e200b6361457f145))
* **openbao:** back up with bsdtar, which the image has ([#3486](https://github.com/uFawkes/fawkes/issues/3486)) ([#3739](https://github.com/uFawkes/fawkes/issues/3739)) ([8c0c089](https://github.com/uFawkes/fawkes/commit/8c0c089e7fe12366cec8c07d384551830ca1542c))
* **openbao:** bring OpenBao back after a stuck or killed backup ([#3486](https://github.com/uFawkes/fawkes/issues/3486)) ([#3744](https://github.com/uFawkes/fawkes/issues/3744)) ([caef500](https://github.com/uFawkes/fawkes/commit/caef500eb4bab89725e44fbdcc35459656f9d1ff))
* **openbao:** end the backup job when the tar pod fails ([#3486](https://github.com/uFawkes/fawkes/issues/3486)) ([#3721](https://github.com/uFawkes/fawkes/issues/3721)) ([3229622](https://github.com/uFawkes/fawkes/commit/32296221d6fd5a09948600bc7fc71eddfd363517))
* **openbao:** let the backup secret use the OpenBao store ([#3486](https://github.com/uFawkes/fawkes/issues/3486)) ([#3697](https://github.com/uFawkes/fawkes/issues/3697)) ([98d1100](https://github.com/uFawkes/fawkes/commit/98d11001946e614c520d68cd99ad725f3080ce7b))
* **openbao:** let the restore check read the unseal key ([#3486](https://github.com/uFawkes/fawkes/issues/3486)) ([#3741](https://github.com/uFawkes/fawkes/issues/3741)) ([44a64a1](https://github.com/uFawkes/fawkes/commit/44a64a120315579b61cd9e93d85d57a7359e3b49))
* **postgresql:** refuse clients without TLS ([#2824](https://github.com/uFawkes/fawkes/issues/2824)) ([#3714](https://github.com/uFawkes/fawkes/issues/3714)) ([5c6ef31](https://github.com/uFawkes/fawkes/commit/5c6ef31c43a51b303a01911f5b11c61ff8bf272f))
* **recovery:** make the OpenBao restore check name its cluster ([#3757](https://github.com/uFawkes/fawkes/issues/3757)) ([42422d9](https://github.com/uFawkes/fawkes/commit/42422d96dafe5afab802a78da0e1b2d9b1730381))
* **scripts:** check the sign-in Secret Backstage reads ([#2629](https://github.com/uFawkes/fawkes/issues/2629)) ([#3749](https://github.com/uFawkes/fawkes/issues/3749)) ([4b385a1](https://github.com/uFawkes/fawkes/commit/4b385a1c553fdb5e1d0d4b3095b7223292b14e27))
* **secrets:** never overwrite a value after a failed read ([#3463](https://github.com/uFawkes/fawkes/issues/3463)) ([#3745](https://github.com/uFawkes/fawkes/issues/3745)) ([d33fe67](https://github.com/uFawkes/fawkes/commit/d33fe67d714f64b0a837ccf5bfa4d0599a70bc95))
* **techdocs:** give the platform status site a home page ([#3705](https://github.com/uFawkes/fawkes/issues/3705)) ([1c0ebb6](https://github.com/uFawkes/fawkes/commit/1c0ebb663c983643d306eb693eca09501e16de3f))
* **tls:** issuer script refuses the wrong cluster ([#2629](https://github.com/uFawkes/fawkes/issues/2629)) ([#3742](https://github.com/uFawkes/fawkes/issues/3742)) ([5ea6a8e](https://github.com/uFawkes/fawkes/commit/5ea6a8e281bcc8f852646db398a97043a2035840))


### Docs

* **adr:** accept ADR-045, deployment config in one file ([#3076](https://github.com/uFawkes/fawkes/issues/3076)) ([#3696](https://github.com/uFawkes/fawkes/issues/3696)) ([f779e33](https://github.com/uFawkes/fawkes/commit/f779e33dfd068542781beed11ffc4eec51eef42b))
* **adr:** propose ADR-047, Backstage sign-in and the app's repo ([#3463](https://github.com/uFawkes/fawkes/issues/3463)) ([#3706](https://github.com/uFawkes/fawkes/issues/3706)) ([739135c](https://github.com/uFawkes/fawkes/commit/739135c2b28dcf97be2772f41d2225ec5de6cdf6))
* **backstage:** store sign-in credentials where they are read ([#2629](https://github.com/uFawkes/fawkes/issues/2629)) ([#3747](https://github.com/uFawkes/fawkes/issues/3747)) ([e950c61](https://github.com/uFawkes/fawkes/commit/e950c614db5606274e0e6e10cf1224d81008ea43))
* **docs:** label the personas unconfirmed and drop unsourced claims ([#3720](https://github.com/uFawkes/fawkes/issues/3720)) ([5320401](https://github.com/uFawkes/fawkes/commit/5320401d4fba7d9772d747ff5ebed6353172d4e0))
* **docs:** name the factory direction and dora's five metrics in the prd ([#3717](https://github.com/uFawkes/fawkes/issues/3717)) ([e91d310](https://github.com/uFawkes/fawkes/commit/e91d310a66df822fb4f2c08784b7ffd3d811dc9a))
* **docs:** try the factory now and let 0.6 and 0.8 wait for a request ([#3718](https://github.com/uFawkes/fawkes/issues/3718)) ([1921053](https://github.com/uFawkes/fawkes/commit/19210538b18cb8849e9fb9fcdd4609789b29b5c7))
* **ingress:** spec and plan for HTTPS by default ([#2854](https://github.com/uFawkes/fawkes/issues/2854)) ([#3734](https://github.com/uFawkes/fawkes/issues/3734)) ([2a27d13](https://github.com/uFawkes/fawkes/commit/2a27d130ef9bf745c59c6389710eca56a8a579ab))
* **prd:** name 0.5 and the org board, fix dead links ([#3666](https://github.com/uFawkes/fawkes/issues/3666)) ([#3709](https://github.com/uFawkes/fawkes/issues/3709)) ([9c2778f](https://github.com/uFawkes/fawkes/commit/9c2778fed5635e640f1a15550bb739e2b60e360e))
* **skills:** document the Skills-Used commit trailer ([#3059](https://github.com/uFawkes/fawkes/issues/3059)) ([#3716](https://github.com/uFawkes/fawkes/issues/3716)) ([b190b54](https://github.com/uFawkes/fawkes/commit/b190b54ff7da1e3d3a78c0957f8982a377704f18))
* **skills:** graduate workflow-security-audit ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3743](https://github.com/uFawkes/fawkes/issues/3743)) ([6c0c4e1](https://github.com/uFawkes/fawkes/commit/6c0c4e1f8ab7a16f62e2c7bfac0a9a541bd7724f))


### Chores

* **backstage:** drop the unused OAuth placeholder Secret ([#2629](https://github.com/uFawkes/fawkes/issues/2629)) ([#3748](https://github.com/uFawkes/fawkes/issues/3748)) ([7b6100b](https://github.com/uFawkes/fawkes/commit/7b6100b63e3a7719d8c5dcdb79ea3a1c8f562643))
* **dora-metrics:** update image tag to 414f1c3 ([#3702](https://github.com/uFawkes/fawkes/issues/3702)) ([6b92139](https://github.com/uFawkes/fawkes/commit/6b921392260edb83b11e39863b50084d2e6ca944))
* **skills:** graduate auto-remediation family ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3694](https://github.com/uFawkes/fawkes/issues/3694)) ([6310066](https://github.com/uFawkes/fawkes/commit/631006611eb550477a5ebd2aa14f46ca4b7d9b86))
* **skills:** graduate capacity-management family ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3695](https://github.com/uFawkes/fawkes/issues/3695)) ([58abe26](https://github.com/uFawkes/fawkes/commit/58abe26f24aa00295e9f9e7572038e616a35469f))
* **smart-alerting:** update image tag to 414f1c3 ([#3703](https://github.com/uFawkes/fawkes/issues/3703)) ([9b21f6b](https://github.com/uFawkes/fawkes/commit/9b21f6b463cdcf9911ce546b3e97c7015460dc4d))
* **space-metrics:** update image tag to 414f1c3 ([#3704](https://github.com/uFawkes/fawkes/issues/3704)) ([7d7a382](https://github.com/uFawkes/fawkes/commit/7d7a382a9d45da890ad7cb18c61c11e940ca077f))

## [0.4.1](https://github.com/uFawkes/fawkes/compare/v0.4.0...v0.4.1) (2026-12-24)


### Added

* **backup:** a Key Vault for each cluster's unseal key copy ([#3643](https://github.com/uFawkes/fawkes/issues/3643)) ([a700772](https://github.com/uFawkes/fawkes/commit/a700772b6e1e0413dc83ba6018f1685d60c7ab29))
* **backup:** add the platform backups storage account ([#3486](https://github.com/uFawkes/fawkes/issues/3486)) ([#3559](https://github.com/uFawkes/fawkes/issues/3559)) ([655caa3](https://github.com/uFawkes/fawkes/commit/655caa3ed6a0b437214eb8476f6a6754105684f5))
* **dex:** add a Grafana client to Argo CD's Dex on AKS ([#3418](https://github.com/uFawkes/fawkes/issues/3418)) ([#3574](https://github.com/uFawkes/fawkes/issues/3574)) ([b473287](https://github.com/uFawkes/fawkes/commit/b473287f6bd69065158d1f8f03b181172bbef243))
* **dora:** record failed deployment recovery time ([#3032](https://github.com/uFawkes/fawkes/issues/3032)) ([#3563](https://github.com/uFawkes/fawkes/issues/3563)) ([b193d36](https://github.com/uFawkes/fawkes/commit/b193d36d5c40776a03d147433ed9adacdf9b90e1))
* **openbao:** back up OpenBao nightly to the cluster's container ([#3644](https://github.com/uFawkes/fawkes/issues/3644)) ([1bd342b](https://github.com/uFawkes/fawkes/commit/1bd342b0074eb964c52a693282f1a00ee67224ea))
* **otel:** turn deploy-event deltas into counters ([#3179](https://github.com/uFawkes/fawkes/issues/3179)) ([#3596](https://github.com/uFawkes/fawkes/issues/3596)) ([bd60bb8](https://github.com/uFawkes/fawkes/commit/bd60bb803b1c7a0c2301f4c9c3ae5a9664353f70))
* **postgresql:** add each cluster's backup store script ([#3486](https://github.com/uFawkes/fawkes/issues/3486)) ([#3594](https://github.com/uFawkes/fawkes/issues/3594)) ([ad0887b](https://github.com/uFawkes/fawkes/commit/ad0887b86bcd210980aa7131ef68847b30fa9360))
* **postgresql:** back up the shared cluster through the plugin ([#3486](https://github.com/uFawkes/fawkes/issues/3486)) ([#3605](https://github.com/uFawkes/fawkes/issues/3605)) ([56063d1](https://github.com/uFawkes/fawkes/commit/56063d14af6e525d3e717b903a0517ee9d7e1964))
* **tls:** a setup script for each cluster's letsencrypt-prod ([#2629](https://github.com/uFawkes/fawkes/issues/2629)) ([#3691](https://github.com/uFawkes/fawkes/issues/3691)) ([851ba8b](https://github.com/uFawkes/fawkes/commit/851ba8bab9e1b5311ee5e959428663e6c970d000))
* **tls:** take letsencrypt-prod out of git ([#2629](https://github.com/uFawkes/fawkes/issues/2629)) ([#3692](https://github.com/uFawkes/fawkes/issues/3692)) ([2646d68](https://github.com/uFawkes/fawkes/commit/2646d68217c67f6ccab0799ac3ac4399e8af7ab0))


### Fixed

* **grafana:** let test users and existing accounts sign in through Dex ([#3418](https://github.com/uFawkes/fawkes/issues/3418)) ([#3663](https://github.com/uFawkes/fawkes/issues/3663)) ([473e07d](https://github.com/uFawkes/fawkes/commit/473e07d9f749363cfd60eb1554cf0570fcb1ab7d))
* **preflight:** advise on the OpenBao path a secret reads ([#3418](https://github.com/uFawkes/fawkes/issues/3418)) ([#3685](https://github.com/uFawkes/fawkes/issues/3685)) ([0d09bef](https://github.com/uFawkes/fawkes/commit/0d09bef80ff94ea4b9ea8931daea0faa1c3f27ef))


### Docs

* **plan:** record the legacy service removal verification ([#3662](https://github.com/uFawkes/fawkes/issues/3662)) ([041555b](https://github.com/uFawkes/fawkes/commit/041555b25cfd9a45e22e368209b18cc080bbe23f))
* **readme:** name 0.4.0 as the current release ([#3661](https://github.com/uFawkes/fawkes/issues/3661)) ([da11168](https://github.com/uFawkes/fawkes/commit/da1116805f3d1e77c6fecca1b80fa1b88635be16))


### Chores

* **backup:** accept the storage logging finding for now ([#3559](https://github.com/uFawkes/fawkes/issues/3559)) ([#3688](https://github.com/uFawkes/fawkes/issues/3688)) ([92f2c4c](https://github.com/uFawkes/fawkes/commit/92f2c4c5a40aa2e8084257bf10936b8c99ea89cb))
* **security:** accept 3644's Trivy findings with path-scoped ignores ([#3687](https://github.com/uFawkes/fawkes/issues/3687)) ([e1328cc](https://github.com/uFawkes/fawkes/commit/e1328cc486fda35b4fbce41c0bb8047983bfa2e1))
* **skills:** graduate incident-detection family ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3693](https://github.com/uFawkes/fawkes/issues/3693)) ([9baf92b](https://github.com/uFawkes/fawkes/commit/9baf92b362d74d7fcab56b598aed8bebc636c701))
* **skills:** graduate incident-triage family ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3686](https://github.com/uFawkes/fawkes/issues/3686)) ([247d651](https://github.com/uFawkes/fawkes/commit/247d651343587ed945bc6d877f58ca85d4e320c1))
* **skills:** graduate log-schema-validation family ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3684](https://github.com/uFawkes/fawkes/issues/3684)) ([4393df1](https://github.com/uFawkes/fawkes/commit/4393df12d991ded1e6eacb25b3bd930fc9af8130))
* **skills:** graduate obs-gitops-load family ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3678](https://github.com/uFawkes/fawkes/issues/3678)) ([fc5f89e](https://github.com/uFawkes/fawkes/commit/fc5f89ea74e4cd557ee9436280446ecf20e9087d))
* **skills:** graduate pipeline-throughput family ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3660](https://github.com/uFawkes/fawkes/issues/3660)) ([27927b1](https://github.com/uFawkes/fawkes/commit/27927b1144853f737b3eefa4c298854fd0a63467))
* **skills:** graduate registry-load family ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3658](https://github.com/uFawkes/fawkes/issues/3658)) ([bb91b4a](https://github.com/uFawkes/fawkes/commit/bb91b4acb2c8ce174fb27ebd81adf7ed88e4ed51))
* **skills:** graduate system-stress family ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3665](https://github.com/uFawkes/fawkes/issues/3665)) ([e52fcfb](https://github.com/uFawkes/fawkes/commit/e52fcfbe83b6b6495e1736765cda66f0499763eb))
* **skills:** skip fenced and secrets-reference examples in the secret check ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3689](https://github.com/uFawkes/fawkes/issues/3689)) ([65f367f](https://github.com/uFawkes/fawkes/commit/65f367f1579e4984f646c32e75778147c70ed61f))

## [0.4.0](https://github.com/uFawkes/fawkes/compare/v0.3.174...v0.4.0) (2026-12-23)


### Added

* **recovery:** check that an OpenBao backup restores ([#3486](https://github.com/uFawkes/fawkes/issues/3486)) ([#3645](https://github.com/uFawkes/fawkes/issues/3645)) ([27ebe70](https://github.com/uFawkes/fawkes/commit/27ebe7078c11b620c61e8808ebe064669b1ad838))
* **services:** remove the ai-code-review service ([#3633](https://github.com/uFawkes/fawkes/issues/3633)) ([b39581e](https://github.com/uFawkes/fawkes/commit/b39581e0898de09a1bd3c7c193e710bcc7707e07))
* **services:** remove the anomaly-detection service ([#3654](https://github.com/uFawkes/fawkes/issues/3654)) ([e7e32c9](https://github.com/uFawkes/fawkes/commit/e7e32c996bc3e5509050b8feafc679e96f09c04b))
* **services:** remove the nps service ([#3631](https://github.com/uFawkes/fawkes/issues/3631)) ([cb1f43c](https://github.com/uFawkes/fawkes/commit/cb1f43c2fcdf57b6febdc7d081072a056a274e84))


### Fixed

* **cert-manager:** never prune letsencrypt-prod before it moves ([#2629](https://github.com/uFawkes/fawkes/issues/2629)) ([#3647](https://github.com/uFawkes/fawkes/issues/3647)) ([ab2ad25](https://github.com/uFawkes/fawkes/commit/ab2ad25ea1517b11dd3b4f94b5d9355498bb9450))
* **design-system:** list placeholder components as experimental ([#2847](https://github.com/uFawkes/fawkes/issues/2847)) ([#3636](https://github.com/uFawkes/fawkes/issues/3636)) ([e0ff1ad](https://github.com/uFawkes/fawkes/commit/e0ff1adcb5cbcbfce90752e2731ac48e6e686fd6))
* **design-system:** repair lint, build and type check; run them in hooks and CI ([#3586](https://github.com/uFawkes/fawkes/issues/3586)) ([1e35c40](https://github.com/uFawkes/fawkes/commit/1e35c40e25161980b6d1e3d45f909b026785a737))
* **dora-metrics:** build on Alpine to clear 85 image findings ([#3618](https://github.com/uFawkes/fawkes/issues/3618)) ([e12fa45](https://github.com/uFawkes/fawkes/commit/e12fa45a0fe07a32ce46dfeed6dc1a50e0575159))
* **prometheus:** run kube-state-metrics v2.21.0 ([#3120](https://github.com/uFawkes/fawkes/issues/3120)) ([#3624](https://github.com/uFawkes/fawkes/issues/3624)) ([5fe6a9f](https://github.com/uFawkes/fawkes/commit/5fe6a9fd64c4d2cf6e9652d2e6fa3d2713f4c7f0))
* **security:** keep the gitleaks allowlist for deleted nps docs ([#3632](https://github.com/uFawkes/fawkes/issues/3632)) ([bd877ed](https://github.com/uFawkes/fawkes/commit/bd877ed52b6435b5006e21ffbbe04f836770eccd))
* **smart-alerting:** build on Alpine to clear 53 image findings ([#3617](https://github.com/uFawkes/fawkes/issues/3617)) ([9a1f937](https://github.com/uFawkes/fawkes/commit/9a1f93794e35461f6ff5674e368357925769c4cd))
* **space-metrics:** build on Alpine to clear 53 image findings ([#3614](https://github.com/uFawkes/fawkes/issues/3614)) ([ee9df92](https://github.com/uFawkes/fawkes/commit/ee9df9293dd59ab55894991a18d50a29444f662b))
* **tests:** drop the stale 3.13.15 from the python-slim pin exception ([#3622](https://github.com/uFawkes/fawkes/issues/3622)) ([3edf84e](https://github.com/uFawkes/fawkes/commit/3edf84ea2a039c01f2fbd925131fabe38eaf7efa))
* **tests:** drop the stale python 3.13.15-slim pin exception ([#2379](https://github.com/uFawkes/fawkes/issues/2379)) ([#3625](https://github.com/uFawkes/fawkes/issues/3625)) ([de226d7](https://github.com/uFawkes/fawkes/commit/de226d70c13c9898d9665cca286ce7d2166f8c7f))


### Docs

* **journeys:** run the Grafana sign-in steps on AKS only ([#3418](https://github.com/uFawkes/fawkes/issues/3418)) ([#3648](https://github.com/uFawkes/fawkes/issues/3648)) ([17efcf5](https://github.com/uFawkes/fawkes/commit/17efcf51be574ae852647de30c2208c736e489a1))
* **plan:** mark AC-BETA-06 passed with the live image check ([#3634](https://github.com/uFawkes/fawkes/issues/3634)) ([4f81b29](https://github.com/uFawkes/fawkes/commit/4f81b29146d8bbc9f47b8870c19082371fb7e784))
* **plan:** move Backstage sign-in to 0.5 and mark AC-BETA-02 and 04 passed ([#3646](https://github.com/uFawkes/fawkes/issues/3646)) ([540a200](https://github.com/uFawkes/fawkes/commit/540a2009a7a4623cbf8e072fed967af685cdd9d5))
* **plan:** plan the cloud-session harness fixes ([#3642](https://github.com/uFawkes/fawkes/issues/3642)) ([5faa5b3](https://github.com/uFawkes/fawkes/commit/5faa5b35766a7a391e018d39670cf83f751fec72))
* **plan:** plan the removal of nps, anomaly-detection and ai-code-review ([#3629](https://github.com/uFawkes/fawkes/issues/3629)) ([00cb9b6](https://github.com/uFawkes/fawkes/commit/00cb9b6f83ecd96dd2fff0d8a4a46ebe9edeb3ec))
* **release:** add the 0.4.0 release notes ([#3653](https://github.com/uFawkes/fawkes/issues/3653)) ([67a1666](https://github.com/uFawkes/fawkes/commit/67a1666be2223908ce458bcd5024f33bffe8b437))
* **security:** accept the setuptools finding in beta-check-fawkes-path ([#3124](https://github.com/uFawkes/fawkes/issues/3124)) ([#3630](https://github.com/uFawkes/fawkes/issues/3630)) ([1bc9fea](https://github.com/uFawkes/fawkes/commit/1bc9fea1f7bd346d988fb398f21476301ab2c1cd))
* **security:** record 16 accepted third-party critical findings ([#3228](https://github.com/uFawkes/fawkes/issues/3228)) ([#3628](https://github.com/uFawkes/fawkes/issues/3628)) ([9d488f3](https://github.com/uFawkes/fawkes/commit/9d488f38a058265b06c2f136aef4183f887ced87))
* **shift-left:** shfmt is v3.15.0 through the shared hook ([#3601](https://github.com/uFawkes/fawkes/issues/3601)) ([#3611](https://github.com/uFawkes/fawkes/issues/3611)) ([45978fe](https://github.com/uFawkes/fawkes/commit/45978fe5be1fc6eb8e68a267d33c451e8da3609a))


### Chores

* **chaos:** take Chaos Mesh out of the default install ([#3117](https://github.com/uFawkes/fawkes/issues/3117)) ([#3623](https://github.com/uFawkes/fawkes/issues/3623)) ([7ff3fcc](https://github.com/uFawkes/fawkes/commit/7ff3fcc1ba168cb6f0433f3b4651387164c34ad1))
* **deps-dev:** bump @babel/preset-typescript in /design-system ([#3657](https://github.com/uFawkes/fawkes/issues/3657)) ([a04ccf1](https://github.com/uFawkes/fawkes/commit/a04ccf1b30b85b4d7512f3b9d608e9522eaa68e9))
* **deps-dev:** bump @rollup/plugin-node-resolve in /design-system ([#3656](https://github.com/uFawkes/fawkes/issues/3656)) ([d1e8def](https://github.com/uFawkes/fawkes/commit/d1e8def64e97c0a0c4da81e50991c647a6bc4fa6))
* **deps-dev:** bump eslint-plugin-storybook ([#3655](https://github.com/uFawkes/fawkes/issues/3655)) ([aceb38d](https://github.com/uFawkes/fawkes/commit/aceb38ddddeb649dd06dff3e635985abf624992b))
* **deps-dev:** bump markdown-it-py from 4.3.0 to 4.4.0 ([#3650](https://github.com/uFawkes/fawkes/issues/3650)) ([a0f7c14](https://github.com/uFawkes/fawkes/commit/a0f7c14413398e41982334cc753b967d9d2a3d9c))
* **deps-dev:** bump mypy from 2.4.1 to 2.5.0 ([#3651](https://github.com/uFawkes/fawkes/issues/3651)) ([78ad183](https://github.com/uFawkes/fawkes/commit/78ad183d222792a9b1a3fd87443515854cb7ec98))
* **deps:** move Redis images to 8.12.2-alpine ([#3601](https://github.com/uFawkes/fawkes/issues/3601)) ([#3606](https://github.com/uFawkes/fawkes/issues/3606)) ([88c9b10](https://github.com/uFawkes/fawkes/commit/88c9b10570b6893054b8448aa8a0943c3dcdfa39))
* **deps:** move the deferred apps' busybox to 1.38.0 ([#3601](https://github.com/uFawkes/fawkes/issues/3601)) ([#3613](https://github.com/uFawkes/fawkes/issues/3613)) ([1387c6a](https://github.com/uFawkes/fawkes/commit/1387c6af46bc6a916eb12a58e9508596dbfe221f))
* **deps:** push busybox 1.38.0 in the registry plane check ([#3601](https://github.com/uFawkes/fawkes/issues/3601)) ([#3607](https://github.com/uFawkes/fawkes/issues/3607)) ([8d87798](https://github.com/uFawkes/fawkes/commit/8d877988f63412a842c6e294ec10befe28d1e6a8))
* **devfiles:** move the AI devfile to TensorFlow 2.22.1 ([#3601](https://github.com/uFawkes/fawkes/issues/3601)) ([#3612](https://github.com/uFawkes/fawkes/issues/3612)) ([0028c5b](https://github.com/uFawkes/fawkes/commit/0028c5b98f5ff7bc3d273c6f7fd4917b78724788))
* **dora-metrics:** update image tag to e12fa45 ([#3621](https://github.com/uFawkes/fawkes/issues/3621)) ([a4d0d9a](https://github.com/uFawkes/fawkes/commit/a4d0d9abcd3f7581fd5ce6979f74bf1577d7569e))
* **skills:** graduate four review skills off the lint allowlist ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3637](https://github.com/uFawkes/fawkes/issues/3637)) ([1bebc84](https://github.com/uFawkes/fawkes/commit/1bebc848d51927a3ae9f5b93c0589bacd2693dbc))
* **skills:** graduate metrics-validation family ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3649](https://github.com/uFawkes/fawkes/issues/3649)) ([0a80f27](https://github.com/uFawkes/fawkes/commit/0a80f27c652d58a926867f6b372d3c01b6fb3706))
* **skills:** graduate the DORA and golden-path skills ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3638](https://github.com/uFawkes/fawkes/issues/3638)) ([bb3b75f](https://github.com/uFawkes/fawkes/commit/bb3b75f223b21ca467d3b27d48ff5c499503945f))
* **skills:** graduate the observability-health family ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3641](https://github.com/uFawkes/fawkes/issues/3641)) ([6a6f06f](https://github.com/uFawkes/fawkes/commit/6a6f06fb2a27e5059159b71e7437a609766cf303))
* **skills:** graduate the workflow and Tekton debug skills ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3639](https://github.com/uFawkes/fawkes/issues/3639)) ([6fb8788](https://github.com/uFawkes/fawkes/commit/6fb8788e1f7a9335485997d930a8cda20f25e473))
* **skills:** graduate trace-propagation family ([#2741](https://github.com/uFawkes/fawkes/issues/2741)) ([#3652](https://github.com/uFawkes/fawkes/issues/3652)) ([29942a7](https://github.com/uFawkes/fawkes/commit/29942a7f19c20cd4995abd5106d41bcb6b2721c9))
* **smart-alerting:** update image tag to 09708d4 ([#3640](https://github.com/uFawkes/fawkes/issues/3640)) ([73bd86b](https://github.com/uFawkes/fawkes/commit/73bd86bb4e651de70d457fdc891a5458b7a8f80f))
* **smart-alerting:** update image tag to 256acc2 ([#3616](https://github.com/uFawkes/fawkes/issues/3616)) ([9bc2898](https://github.com/uFawkes/fawkes/commit/9bc2898da5e5d7ab883021eb47dde899c5691936))
* **smart-alerting:** update image tag to 88c9b10 ([#3627](https://github.com/uFawkes/fawkes/issues/3627)) ([3f6d4cf](https://github.com/uFawkes/fawkes/commit/3f6d4cfb78e704d171be16f8fe28de50f746ce7a))
* **space-metrics:** update image tag to 8b7e5ba ([#3592](https://github.com/uFawkes/fawkes/issues/3592)) ([c393a3d](https://github.com/uFawkes/fawkes/commit/c393a3d767e5c6f391945cdff1eaa7ab70824ebb))
* **space-metrics:** update image tag to ee9df92 ([#3620](https://github.com/uFawkes/fawkes/issues/3620)) ([791ebdb](https://github.com/uFawkes/fawkes/commit/791ebdb654f71cb498b841284082fbfbc89d885f))

## [0.3.174](https://github.com/uFawkes/fawkes/compare/v0.3.173...v0.3.174) (2026-12-23)


### Added

* **dora:** record availability per production service ([#3031](https://github.com/uFawkes/fawkes/issues/3031)) ([#3565](https://github.com/uFawkes/fawkes/issues/3565)) ([fa678cd](https://github.com/uFawkes/fawkes/commit/fa678cd9d741eb9e4212a70e80482043cd44dd5b))
* **ingress:** let Prometheus scrape ingress-nginx ([#3031](https://github.com/uFawkes/fawkes/issues/3031)) ([#3568](https://github.com/uFawkes/fawkes/issues/3568)) ([be3158e](https://github.com/uFawkes/fawkes/commit/be3158e62df82f055a0339ad46b56a728c5bc7b7))
* **postgresql:** install the Barman Cloud Plugin ([#3486](https://github.com/uFawkes/fawkes/issues/3486)) ([#3580](https://github.com/uFawkes/fawkes/issues/3580)) ([d73a2ba](https://github.com/uFawkes/fawkes/commit/d73a2ba8271e62e15b99e03341b448e8056d237a))
* **scripts:** judge image findings by the 0.4 rule ([#3575](https://github.com/uFawkes/fawkes/issues/3575)) ([224dfce](https://github.com/uFawkes/fawkes/commit/224dfce6dc18932d0fbd32649de0e4f5d6dd4009))


### Fixed

* **kyverno:** drop the dead vault exclusion from the non-root policy ([#3579](https://github.com/uFawkes/fawkes/issues/3579)) ([5b9e62c](https://github.com/uFawkes/fawkes/commit/5b9e62ceae2b4efb20d267dfac4087263d88c218))
* **lint:** drop the unknown severity directive from .shellcheckrc ([#3608](https://github.com/uFawkes/fawkes/issues/3608)) ([7413ada](https://github.com/uFawkes/fawkes/commit/7413adac7ca8ca369ca296fdfacdac78027342e1))
* **score:** deploy to the golden-path namespaces and their stores ([#3597](https://github.com/uFawkes/fawkes/issues/3597)) ([fa74c24](https://github.com/uFawkes/fawkes/commit/fa74c249a115f5adf22ab0e7fbaae339a0bc1c57))


### Docs

* **journeys:** note the bound Grafana sign-in steps ([#3418](https://github.com/uFawkes/fawkes/issues/3418)) ([#3604](https://github.com/uFawkes/fawkes/issues/3604)) ([682bec5](https://github.com/uFawkes/fawkes/commit/682bec544da74c90036caae3b37b284275351d09))
* **openbao:** replace Vault in five demo, sizing and DORA pages ([#3562](https://github.com/uFawkes/fawkes/issues/3562)) ([ac8ed1f](https://github.com/uFawkes/fawkes/commit/ac8ed1ffc51f49c7c0a0ad06b8cfa16b8ca7b90b))
* **openbao:** replace Vault in five more pages, the most matches first ([#3560](https://github.com/uFawkes/fawkes/issues/3560)) ([1b9790e](https://github.com/uFawkes/fawkes/commit/1b9790ec3212692b445657e1bcd60d5e4b265a5b))
* **openbao:** replace Vault in five tutorial and how-to pages ([#3566](https://github.com/uFawkes/fawkes/issues/3566)) ([d3c407c](https://github.com/uFawkes/fawkes/commit/d3c407cc0e144bff5bca7fef0ff1af5a5fc37069))
* **openbao:** replace Vault in getting started, GitOps and 3 more ([#3564](https://github.com/uFawkes/fawkes/issues/3564)) ([fb9dfc1](https://github.com/uFawkes/fawkes/commit/fb9dfc1291c6fbc26dce1f8a3cf08d29b6747d4b))
* **openbao:** replace Vault in golden path, index and deploy pages ([#3569](https://github.com/uFawkes/fawkes/issues/3569)) ([ceb2c85](https://github.com/uFawkes/fawkes/commit/ceb2c8553f28daf4d157632a3786a14379b2086c))
* **openbao:** replace Vault in impact map, planes and two more ([#3572](https://github.com/uFawkes/fawkes/issues/3572)) ([1753b73](https://github.com/uFawkes/fawkes/commit/1753b73b61a8c65ed1d8c4ecb0616080c7efd70e))
* **recovery:** record that OpenBao uses pebbledb, not Raft ([#3486](https://github.com/uFawkes/fawkes/issues/3486)) ([#3603](https://github.com/uFawkes/fawkes/issues/3603)) ([d407283](https://github.com/uFawkes/fawkes/commit/d407283f53bd8d4e5723bae246c8f02594857e19))
* **score:** write OpenBao secret paths as put-secret.sh stores them ([#3581](https://github.com/uFawkes/fawkes/issues/3581)) ([825ed3f](https://github.com/uFawkes/fawkes/commit/825ed3fcc4728f2dc6841f3119d8c83c34dbde09))


### Chores

* **deps-dev:** bump @babel/preset-react in /design-system ([#3588](https://github.com/uFawkes/fawkes/issues/3588)) ([e4c537b](https://github.com/uFawkes/fawkes/commit/e4c537b9f9e8897b3610d21d95b85544d0959e75))
* **deps-dev:** bump @testing-library/jest-dom in /design-system ([#3591](https://github.com/uFawkes/fawkes/issues/3591)) ([6ebbf6d](https://github.com/uFawkes/fawkes/commit/6ebbf6d3c3b0092c29f93c2be64c657b0e8f8570))
* **deps-dev:** bump babel-loader in /design-system ([#3590](https://github.com/uFawkes/fawkes/issues/3590)) ([0226960](https://github.com/uFawkes/fawkes/commit/02269604dd6bf65c9b8fef11a0f0a08072dc65ff))
* **deps-dev:** bump boto3 ([#3582](https://github.com/uFawkes/fawkes/issues/3582)) ([ca1249a](https://github.com/uFawkes/fawkes/commit/ca1249a18f4c2d921604358b20df9c7e149b6702))
* **deps-dev:** bump hypothesis from 6.174.1 to 6.177.0 ([#3583](https://github.com/uFawkes/fawkes/issues/3583)) ([25045fd](https://github.com/uFawkes/fawkes/commit/25045fda0045f45504a3334b6cfd319014234341))
* **deps-dev:** bump prettier from 3.7.4 to 3.10.3 in /design-system ([#3589](https://github.com/uFawkes/fawkes/issues/3589)) ([e7b2d8d](https://github.com/uFawkes/fawkes/commit/e7b2d8d645a7afe6bbdef76fdbe585c543523dd2))
* **deps-dev:** bump the npm-patch group ([#3587](https://github.com/uFawkes/fawkes/issues/3587)) ([575a206](https://github.com/uFawkes/fawkes/commit/575a20640ddca1b81a7c1c76ed82abaefbda1c0d))
* **deps:** align make lint-go with CI's golangci-lint ([#2385](https://github.com/uFawkes/fawkes/issues/2385)) ([#3600](https://github.com/uFawkes/fawkes/issues/3600)) ([3c680da](https://github.com/uFawkes/fawkes/commit/3c680dac8702de184f8e2c6b35717113c4ce805b))
* **deps:** bump aws-actions/configure-aws-credentials ([#3593](https://github.com/uFawkes/fawkes/issues/3593)) ([53fd650](https://github.com/uFawkes/fawkes/commit/53fd650d222d2611e7bf77c98924ec32d00364dd))
* **design-system:** move React to 19 together and hold ESLint 10 ([#3577](https://github.com/uFawkes/fawkes/issues/3577)) ([a4a7224](https://github.com/uFawkes/fawkes/commit/a4a7224a68fd675904866b9f720fefc839375483))
* **dora-metrics:** update image tag to 8b7e5ba ([#3585](https://github.com/uFawkes/fawkes/issues/3585)) ([d0f2561](https://github.com/uFawkes/fawkes/commit/d0f2561596a98732db575984d0ab55b8983bf612))
* **templates:** run the Node.js template on node alpine ([#2385](https://github.com/uFawkes/fawkes/issues/2385)) ([#3602](https://github.com/uFawkes/fawkes/issues/3602)) ([b19c51f](https://github.com/uFawkes/fawkes/commit/b19c51f7db106396d175ecf3827b6f0b7b33e599))

## [0.3.173](https://github.com/uFawkes/fawkes/compare/v0.3.172...v0.3.173) (2026-12-23)


### Added

* **infra:** add D4as_v6 node pools beside the old ones ([#3495](https://github.com/uFawkes/fawkes/issues/3495)) ([#3512](https://github.com/uFawkes/fawkes/issues/3512)) ([9c2435f](https://github.com/uFawkes/fawkes/commit/9c2435f812462132820a31473f54479f54e741a4))
* **infra:** drop the old D4ads_v6 user pool from the dev cluster ([#3495](https://github.com/uFawkes/fawkes/issues/3495)) ([#3513](https://github.com/uFawkes/fawkes/issues/3513)) ([2065aa6](https://github.com/uFawkes/fawkes/commit/2065aa652b3f9d9ccd252a7c6893e65ab860eb2f))
* **infra:** make sysv6 the dev cluster's default system pool ([#3495](https://github.com/uFawkes/fawkes/issues/3495)) ([#3514](https://github.com/uFawkes/fawkes/issues/3514)) ([9f3aa0c](https://github.com/uFawkes/fawkes/commit/9f3aa0c37e1e9419ae2a52457f8507a6420e2fc6))
* **scripts:** add a request-vs-use table from Prometheus ([#3508](https://github.com/uFawkes/fawkes/issues/3508)) ([#3516](https://github.com/uFawkes/fawkes/issues/3516)) ([7514a9a](https://github.com/uFawkes/fawkes/commit/7514a9ab4f5a5259c422bbab52fd586d945fb7ba))
* **scripts:** add board-migrate to copy Project 7 cards into the org ([#3537](https://github.com/uFawkes/fawkes/issues/3537)) ([ed97c20](https://github.com/uFawkes/fawkes/commit/ed97c20aa1ef27736086bf1de71076579de40f94))
* **scripts:** point board-sync and weekly-audit at the org board ([#3541](https://github.com/uFawkes/fawkes/issues/3541)) ([067034f](https://github.com/uFawkes/fawkes/commit/067034fea4580717277c84b7c0da4cafc1e82767))


### Fixed

* **ci:** push service images with a token that can write to paruff ([#3531](https://github.com/uFawkes/fawkes/issues/3531)) ([920c6e0](https://github.com/uFawkes/fawkes/commit/920c6e064d8152c8acee4f39e6e254e8e27bbf86))
* **ci:** verify image signatures against the uFawkes owner ([#3520](https://github.com/uFawkes/fawkes/issues/3520)) ([eebce6d](https://github.com/uFawkes/fawkes/commit/eebce6d1bdfca1a47218f620fda9adaa378c7db3))
* **scripts:** keep every accepted image finding in one list ([#3540](https://github.com/uFawkes/fawkes/issues/3540)) ([2bf0d25](https://github.com/uFawkes/fawkes/commit/2bf0d25a4385c3f022b8fcbed873f4e206d365d6))
* **scripts:** read the GraphQL quota from GraphQL in board-migrate ([#3539](https://github.com/uFawkes/fawkes/issues/3539)) ([307f93c](https://github.com/uFawkes/fawkes/commit/307f93c4ec3f4579b1fe72a9b5ac6e4ce16389f2))
* **scripts:** show the card total when board-migrate verify agrees ([#3548](https://github.com/uFawkes/fawkes/issues/3548)) ([4fc3b64](https://github.com/uFawkes/fawkes/commit/4fc3b64723e857f4fa9a6cb6164ecc4b9c1b2d2d))
* **tekton:** accept three image findings that can't be reached ([#3549](https://github.com/uFawkes/fawkes/issues/3549)) ([42456b9](https://github.com/uFawkes/fawkes/commit/42456b9c341d33596ff0ca0f7893d708381c2115))
* **templates:** move the Java template to Spring Boot 4.2.1 ([#3546](https://github.com/uFawkes/fawkes/issues/3546)) ([5f4c41e](https://github.com/uFawkes/fawkes/commit/5f4c41e3ef6656cbbcea67693f1ba77c28048c7b))


### Docs

* **3177:** record the owner's answers in the heads-up display spec ([#3558](https://github.com/uFawkes/fawkes/issues/3558)) ([2bfecc9](https://github.com/uFawkes/fawkes/commit/2bfecc9e9f23f8e065fc43cf6e2f00c61c46d88e))
* **agents:** point planning at the PRD and milestones ([#3525](https://github.com/uFawkes/fawkes/issues/3525)) ([d65ee32](https://github.com/uFawkes/fawkes/commit/d65ee328dd60ec560191960b7c698e5dcb8314d3))
* **agents:** point the board links and commands at the org board ([#3545](https://github.com/uFawkes/fawkes/issues/3545)) ([ec2a557](https://github.com/uFawkes/fawkes/commit/ec2a55767edb94aca127a05de455cf590f36c014))
* **backlog:** send readers to the board, not the archived queue ([#3527](https://github.com/uFawkes/fawkes/issues/3527)) ([b35494c](https://github.com/uFawkes/fawkes/commit/b35494c985c320798e3bd60258e06d8416119d6e))
* **inventory:** point the Backstage plugins row at [#3463](https://github.com/uFawkes/fawkes/issues/3463) ([#3557](https://github.com/uFawkes/fawkes/issues/3557)) ([4da29b0](https://github.com/uFawkes/fawkes/commit/4da29b080682daa3ef7f7780605f041975c71e76))
* **plan:** add a 3-day request-vs-use table and fix a no-usage crash ([#3508](https://github.com/uFawkes/fawkes/issues/3508)) ([#3517](https://github.com/uFawkes/fawkes/issues/3517)) ([d839b96](https://github.com/uFawkes/fawkes/commit/d839b96a4b0354112cfaf7c87a9d1a09a42f3919))
* **plan:** define AC-BETA-06 as the 0.4 epic does ([#3522](https://github.com/uFawkes/fawkes/issues/3522)) ([d95368d](https://github.com/uFawkes/fawkes/commit/d95368d3dba089ae583588872a7d9b55f448b1c6))
* **plan:** let dated acceptances satisfy AC-BETA-06 ([#3538](https://github.com/uFawkes/fawkes/issues/3538)) ([fddd29e](https://github.com/uFawkes/fawkes/commit/fddd29ec83773db7f940f0a52a65e922f57f164f))
* **plan:** narrow the 0.4 image finding rule ([#3554](https://github.com/uFawkes/fawkes/issues/3554)) ([a147121](https://github.com/uFawkes/fawkes/commit/a147121029da03577e166754d465e197ac02c187))
* **plan:** plan the move of the suite board to the uFawkes org ([#3534](https://github.com/uFawkes/fawkes/issues/3534)) ([9576aa2](https://github.com/uFawkes/fawkes/commit/9576aa2e4e5b2e9719bd2504d638b93979e75e64))
* **plan:** record the board cutover and the two steps still open ([#3552](https://github.com/uFawkes/fawkes/issues/3552)) ([651791e](https://github.com/uFawkes/fawkes/commit/651791ee8b3bf9487227d3f377887af477a0505e))
* **plan:** record the board move decisions and batch 1 result ([#3535](https://github.com/uFawkes/fawkes/issues/3535)) ([86f66f7](https://github.com/uFawkes/fawkes/commit/86f66f717049143fe6cdd3043622cddd56456793))
* **plan:** refresh the AC-BETA evidence tracker waiting-on cells ([#3521](https://github.com/uFawkes/fawkes/issues/3521)) ([0f79413](https://github.com/uFawkes/fawkes/commit/0f79413f3199de19fc9f4929216155094fb400e1))
* **plan:** say infra/azure is applied by hand, not by CI ([#3495](https://github.com/uFawkes/fawkes/issues/3495)) ([#3515](https://github.com/uFawkes/fawkes/issues/3515)) ([9e1da05](https://github.com/uFawkes/fawkes/commit/9e1da0594055d4c3d9d4b16be755ea54fefa0ec8))
* **plan:** use the GitHub milestone names in the roadmap and PRD ([#3523](https://github.com/uFawkes/fawkes/issues/3523)) ([5fb6864](https://github.com/uFawkes/fawkes/commit/5fb686438717afca22f5b087feefc3848ea8dd04))
* **platform:** fix the apps-deferred README contents ([#3528](https://github.com/uFawkes/fawkes/issues/3528)) ([75de892](https://github.com/uFawkes/fawkes/commit/75de892fef0149d919313e848ceef0767e460300))
* point the board links and commands at the uFawkes org board ([#3544](https://github.com/uFawkes/fawkes/issues/3544)) ([6a3c625](https://github.com/uFawkes/fawkes/commit/6a3c6250d8a909d7fe0b6d9dd7cde78be28aebdc))
* **prd:** make milestones and the board own scope ([#3524](https://github.com/uFawkes/fawkes/issues/3524)) ([6520354](https://github.com/uFawkes/fawkes/commit/6520354c8bb7ece732591c0a1088001966952cd1))
* **readme:** point the roadmap links at the release roadmap ([#3526](https://github.com/uFawkes/fawkes/issues/3526)) ([a6c977e](https://github.com/uFawkes/fawkes/commit/a6c977e876a832c9d8793962ee2da38e372381ea))
* remove the closed Questions_for_Phil handoffs ([#3529](https://github.com/uFawkes/fawkes/issues/3529)) ([7c704b4](https://github.com/uFawkes/fawkes/commit/7c704b4a088a829ab7248977a16d6289125e62a8))


### Changed

* **platform:** lower Backstage and Grafana CPU requests to 50m ([#3508](https://github.com/uFawkes/fawkes/issues/3508)) ([#3519](https://github.com/uFawkes/fawkes/issues/3519)) ([d4afcba](https://github.com/uFawkes/fawkes/commit/d4afcba502abc632b55f2460ca96ce17f76ac39a))
* **platform:** lower db-shared-dev CPU request to 100m ([#3508](https://github.com/uFawkes/fawkes/issues/3508)) ([#3518](https://github.com/uFawkes/fawkes/issues/3518)) ([cee5b6b](https://github.com/uFawkes/fawkes/commit/cee5b6b96d92d6b5caa295e73c859fc61a7422e4))
* **prometheus:** run the DORA recording rules every 3 minutes ([#3551](https://github.com/uFawkes/fawkes/issues/3551)) ([4a100cf](https://github.com/uFawkes/fawkes/commit/4a100cfecd79da11aae0e418cf5104af04865430))


### Chores

* **deps-dev:** bump minimatch in /design-system ([#3530](https://github.com/uFawkes/fawkes/issues/3530)) ([5be4c9d](https://github.com/uFawkes/fawkes/commit/5be4c9daeaadeab3195027d123ff9219563260d9))
* **pins:** finish [#2385](https://github.com/uFawkes/fawkes/issues/2385)'s image pins ([#3555](https://github.com/uFawkes/fawkes/issues/3555)) ([c5a8370](https://github.com/uFawkes/fawkes/commit/c5a83705ff796e6fddb30a554057de0f3d37bf17))
* **scripts:** add a read-only status script for verify runs ([#2353](https://github.com/uFawkes/fawkes/issues/2353)) ([#3510](https://github.com/uFawkes/fawkes/issues/3510)) ([bf5ed6e](https://github.com/uFawkes/fawkes/commit/bf5ed6eb8e07cc188c1dc0024b35afa54a9e5ec1))
* **smart-alerting:** update image tag to 6332ddb ([#3536](https://github.com/uFawkes/fawkes/issues/3536)) ([4e352b5](https://github.com/uFawkes/fawkes/commit/4e352b50d58a7bb32a357f0204e1cdbde0db92b7))
* **smart-alerting:** update image tag to eed4f6f ([#3533](https://github.com/uFawkes/fawkes/issues/3533)) ([6332ddb](https://github.com/uFawkes/fawkes/commit/6332ddb93e1e058e39ab0823e3053fa2966a04e4))
* **tekton:** Paketo builder 0.0.252 and run image 0.0.180, no kaniko wording ([#3220](https://github.com/uFawkes/fawkes/issues/3220)) ([#3553](https://github.com/uFawkes/fawkes/issues/3553)) ([2548091](https://github.com/uFawkes/fawkes/commit/25480912978dc6a716ae196f8efe72d31d14db16))

## [0.3.172](https://github.com/uFawkes/fawkes/compare/v0.3.171...v0.3.172) (2026-12-22)


### Added

* **ci:** print why each app is unhealthy when the verify check fails ([#2353](https://github.com/uFawkes/fawkes/issues/2353)) ([#3500](https://github.com/uFawkes/fawkes/issues/3500)) ([fc9198d](https://github.com/uFawkes/fawkes/commit/fc9198d0cc2e2dc2e7a54171e03c943bc3b76f88))
* **ci:** size the verification user pool from an input ([#2353](https://github.com/uFawkes/fawkes/issues/2353)) ([#3483](https://github.com/uFawkes/fawkes/issues/3483)) ([5ee1edf](https://github.com/uFawkes/fawkes/commit/5ee1edfced958de705f6360ac4777c2f69953ee0))
* **ci:** take the verification group name and region as inputs ([#2353](https://github.com/uFawkes/fawkes/issues/2353)) ([#3492](https://github.com/uFawkes/fawkes/issues/3492)) ([5c39b94](https://github.com/uFawkes/fawkes/commit/5c39b94110abb25019b56d4aa4cf984b2fb76440))


### Fixed

* **argocd:** give the LAN Argo CD its LAN ingress address, not loopback ([#3476](https://github.com/uFawkes/fawkes/issues/3476)) ([6f48745](https://github.com/uFawkes/fawkes/commit/6f4874504bd33a6a24e6ca220da94a9646f167fe))
* **argocd:** let golden-path projects source the uFawkes repos ([#3504](https://github.com/uFawkes/fawkes/issues/3504)) ([996b51a](https://github.com/uFawkes/fawkes/commit/996b51ac2cbf5661d1aecd3ae6c1407c9c0455dc))
* **ci:** add a destroy-only mode and OIDC for the verify destroy ([#2353](https://github.com/uFawkes/fawkes/issues/2353)) ([#3497](https://github.com/uFawkes/fawkes/issues/3497)) ([84f939c](https://github.com/uFawkes/fawkes/commit/84f939cfa33f842a66923616933b5751f4fc6aa7))
* **ci:** call the shared workflows at uFawkes/uFawkesPipe ([#3484](https://github.com/uFawkes/fawkes/issues/3484)) ([8ac4aaa](https://github.com/uFawkes/fawkes/commit/8ac4aaa8aae1d6d3e9128c44af785e5d4806bec3))
* **ci:** destroy the verify cluster without draining its node pools ([#2353](https://github.com/uFawkes/fawkes/issues/2353)) ([#3499](https://github.com/uFawkes/fawkes/issues/3499)) ([86a525b](https://github.com/uFawkes/fawkes/commit/86a525bf8a37a96400089c309c7d39c3c2b6c412))
* **ci:** log in to Azure again before the destroy steps ([#2353](https://github.com/uFawkes/fawkes/issues/2353)) ([#3488](https://github.com/uFawkes/fawkes/issues/3488)) ([c52285e](https://github.com/uFawkes/fawkes/commit/c52285e2a7a03038baa4d90ffa5ea498bd90c9a3))
* **platform:** name the golden-path repos under uFawkes after the move ([#3490](https://github.com/uFawkes/fawkes/issues/3490)) ([7b651ed](https://github.com/uFawkes/fawkes/commit/7b651ed345eeb3edf211aa9afb7dca13457d2e62))
* **rbac:** let the verifier read what the AKS smoke report checks ([#3498](https://github.com/uFawkes/fawkes/issues/3498)) ([b192598](https://github.com/uFawkes/fawkes/commit/b1925983717da95aaac034e2ddfe91d0b328f71a))


### Docs

* **dora:** spike CDEvents into the DORA rules ([#3179](https://github.com/uFawkes/fawkes/issues/3179)) ([#3481](https://github.com/uFawkes/fawkes/issues/3481)) ([583c0b2](https://github.com/uFawkes/fawkes/commit/583c0b2e2392feda0d481a085585447ecf3e7132))
* **hud:** 0.7 intent, spec and Backstage plugin check ([#3177](https://github.com/uFawkes/fawkes/issues/3177)) ([#3480](https://github.com/uFawkes/fawkes/issues/3480)) ([32ade57](https://github.com/uFawkes/fawkes/commit/32ade57239e58d32fb9706ad030dc7a39e250a02))
* **plan:** keep the D4as_v6 move in West Europe, in place ([#3495](https://github.com/uFawkes/fawkes/issues/3495)) ([#3505](https://github.com/uFawkes/fawkes/issues/3505)) ([e3cb627](https://github.com/uFawkes/fawkes/commit/e3cb627bd374b4970cf0a2de9821bc6e068311bf))
* **plan:** plan the dev cluster move to D4as_v6, Spain first ([#3495](https://github.com/uFawkes/fawkes/issues/3495)) ([#3496](https://github.com/uFawkes/fawkes/issues/3496)) ([dfb68dc](https://github.com/uFawkes/fawkes/commit/dfb68dc982869a5fc603e9089b45514e3d432c0a))
* **recovery:** plan the backup restore and alert delivery checks ([#3486](https://github.com/uFawkes/fawkes/issues/3486)) ([#3494](https://github.com/uFawkes/fawkes/issues/3494)) ([acac0a4](https://github.com/uFawkes/fawkes/commit/acac0a4d6ffbf194e2b3ef82fa17c8dabf132fdf))
* **runbook:** create the OpenBao key and store secrets in the install ([#2353](https://github.com/uFawkes/fawkes/issues/2353)) ([#3509](https://github.com/uFawkes/fawkes/issues/3509)) ([4d78d43](https://github.com/uFawkes/fawkes/commit/4d78d430594b97b6f402e16195a6a3b46d2c0716))


### Chores

* **deps:** bump the github-actions-patch group with 2 updates ([#3474](https://github.com/uFawkes/fawkes/issues/3474)) ([951e95f](https://github.com/uFawkes/fawkes/commit/951e95f17f03f9776b6b21f520a6821dabe55f34))
* **smart-alerting:** update image tag to 12e8eac ([#3390](https://github.com/uFawkes/fawkes/issues/3390)) ([9845d53](https://github.com/uFawkes/fawkes/commit/9845d53d28afa692fd1909cff966ae66cca1fbb2))

## [0.3.171](https://github.com/paruff/fawkes/compare/v0.3.170...v0.3.171) (2026-12-22)


### Added

* **backstage:** re-land the HTTPS sign-in Ingress ([#2629](https://github.com/paruff/fawkes/issues/2629)) ([#3462](https://github.com/paruff/fawkes/issues/3462)) ([febafee](https://github.com/paruff/fawkes/commit/febafeea2d3473425c75bc11856655fbe0b8865a))


### Fixed

* **grafana:** DORA alert list uses Grafana 13 panel options ([#3168](https://github.com/paruff/fawkes/issues/3168)) ([#3458](https://github.com/paruff/fawkes/issues/3458)) ([d70f390](https://github.com/paruff/fawkes/commit/d70f39013a6a10ac89ab6559df7bc5a84786a8ea))
* **tekton:** promotion opens a production PR, never merges one ([#3053](https://github.com/paruff/fawkes/issues/3053)) ([#3461](https://github.com/paruff/fawkes/issues/3461)) ([5f4b5c8](https://github.com/paruff/fawkes/commit/5f4b5c8082a4142ef65eb3a3fe850d1acf285ab6))


### Chores

* **bootstrap:** remove the unused golden-paths AppProject ([#3258](https://github.com/paruff/fawkes/issues/3258)) ([#3459](https://github.com/paruff/fawkes/issues/3459)) ([b8c1cbb](https://github.com/paruff/fawkes/commit/b8c1cbbc59585879633fad43fe4b270557934507))

## [0.3.170](https://github.com/paruff/fawkes/compare/v0.3.169...v0.3.170) (2026-12-21)


### Chores

* **agents:** stage explicit paths; allow gh event listen ([#3456](https://github.com/paruff/fawkes/issues/3456)) ([520ff51](https://github.com/paruff/fawkes/commit/520ff515254dad0f09e4f17fe3a1811c7fcd02d0))

## [0.3.169](https://github.com/paruff/fawkes/compare/v0.3.168...v0.3.169) (2026-12-21)


### Added

* **backstage:** show the nightly platform status as a TechDocs page ([#3410](https://github.com/paruff/fawkes/issues/3410)) ([75320c4](https://github.com/paruff/fawkes/commit/75320c462049a8b891a4661c12d6361c9cfbb7c3))
* **backstage:** turn on GitHub sign-in for the people in catalog/org.yaml ([#3414](https://github.com/paruff/fawkes/issues/3414)) ([c09c903](https://github.com/paruff/fawkes/commit/c09c9030e42526873bfd025f279b966038a12d55))
* **make:** hide epic checks from help, list them by capability ([#3421](https://github.com/paruff/fawkes/issues/3421)) ([3172d9a](https://github.com/paruff/fawkes/commit/3172d9a89e3bd2051bc57b44ef9bfbb277ba95d6))
* **make:** journey-named targets, shown first in make help ([#3403](https://github.com/paruff/fawkes/issues/3403)) ([411f050](https://github.com/paruff/fawkes/commit/411f0503d84a23cba47c7913d2e4bd7e3a7f18bd))
* **openbao:** a roles-admin to change roles after first start ([#3396](https://github.com/paruff/fawkes/issues/3396)) ([efe9f0c](https://github.com/paruff/fawkes/commit/efe9f0c51cdc854328ddc52f96939e555f124146)), closes [#2529](https://github.com/paruff/fawkes/issues/2529)
* **scripts:** add preflight to check Fawkes is ready ([#3420](https://github.com/paruff/fawkes/issues/3420)) ([65dd228](https://github.com/paruff/fawkes/commit/65dd2280f08c43b4d0f87bfc66cf822d8a5732cd)), closes [#3415](https://github.com/paruff/fawkes/issues/3415)
* **secrets:** a store and OpenBao role per golden-path environment ([#3371](https://github.com/paruff/fawkes/issues/3371)) ([4268c80](https://github.com/paruff/fawkes/commit/4268c801b3742620aa4c4132b3937b26b3a3d2ab))
* **status:** keep 14 nights of suite reports for the page ([#3417](https://github.com/paruff/fawkes/issues/3417)) ([#3444](https://github.com/paruff/fawkes/issues/3444)) ([6a7fcc9](https://github.com/paruff/fawkes/commit/6a7fcc94767a114ba7c27ec125464b94783aa8bf))
* **status:** list every nightly suite per environment ([#3417](https://github.com/paruff/fawkes/issues/3417)) ([#3426](https://github.com/paruff/fawkes/issues/3426)) ([e9e3fc0](https://github.com/paruff/fawkes/commit/e9e3fc0a8a85cd5e4ba23df08e92251fc01edfa0))
* **status:** mark each suite's last 7 nights on the page ([#3417](https://github.com/paruff/fawkes/issues/3417)) ([#3446](https://github.com/paruff/fawkes/issues/3446)) ([70c6653](https://github.com/paruff/fawkes/commit/70c6653cc15f6d26f7cb04377ca02e2f7b575f34))
* **status:** write a suite's JUnit result as a status report ([#3417](https://github.com/paruff/fawkes/issues/3417)) ([#3427](https://github.com/paruff/fawkes/issues/3427)) ([359eb20](https://github.com/paruff/fawkes/commit/359eb200343249080b2d4e34c0e3ed19126900b5))


### Fixed

* **agents:** deny builder writes to Argo CD Application manifests ([#3442](https://github.com/paruff/fawkes/issues/3442)) ([77a957c](https://github.com/paruff/fawkes/commit/77a957c24ab061b75dbb6f60d2be02eb307ddf65))
* **argocd:** give the LAN Dex config an empty connectors list ([#3429](https://github.com/paruff/fawkes/issues/3429)) ([4fc48d0](https://github.com/paruff/fawkes/commit/4fc48d0c139da66fe47b3ec72d9ef9992c9d8fa9))
* **argocd:** requests and limits for the ApplicationSet controller ([#3402](https://github.com/paruff/fawkes/issues/3402)) ([15e92c7](https://github.com/paruff/fawkes/commit/15e92c7ddf9051deee223458e16d6bd25cd76c63))
* **azure:** keep AKS on the preview API azurerm used ([#3405](https://github.com/paruff/fawkes/issues/3405)) ([ce7f00f](https://github.com/paruff/fawkes/commit/ce7f00f80f8290786032b0b6529ff07234152e46))
* **hooks:** pre-push pytest hook puts its venv first on PATH ([#3453](https://github.com/paruff/fawkes/issues/3453)) ([7b9bdbe](https://github.com/paruff/fawkes/commit/7b9bdbe183ae060b2d30baf91715839f51ff530d))
* **make:** drop setup-vscode, whose script never existed ([#3400](https://github.com/paruff/fawkes/issues/3400)) ([82a7463](https://github.com/paruff/fawkes/commit/82a746381576741e5b8e0aea456de301ed62d760))
* **scripts:** preflight checks every ClusterSecretStore ([#3432](https://github.com/paruff/fawkes/issues/3432)) ([02d9713](https://github.com/paruff/fawkes/commit/02d97130ff4399a462ba03e21a8b3af285a8fd51))
* **scripts:** preflight only warns on the LAN GitHub OAuth secrets ([#3430](https://github.com/paruff/fawkes/issues/3430)) ([08cec91](https://github.com/paruff/fawkes/commit/08cec91db2cbbcc21c6b42c07760695c94b67dfc))
* **scripts:** verification judges running images only ([#3058](https://github.com/paruff/fawkes/issues/3058)) ([#3451](https://github.com/paruff/fawkes/issues/3451)) ([eead644](https://github.com/paruff/fawkes/commit/eead6441b84a4b0293480c43f1c001a2591e9146))
* **secrets:** stop applying the two stores AKS's OpenBao cannot serve ([#3431](https://github.com/paruff/fawkes/issues/3431)) ([0b4866e](https://github.com/paruff/fawkes/commit/0b4866ee4b7d17695a9f55ddae86f050d5e79f57))
* **tekton:** sign golden-path images in the format Kyverno reads ([#3404](https://github.com/paruff/fawkes/issues/3404)) ([3d8d9b0](https://github.com/paruff/fawkes/commit/3d8d9b0b1a58153df4b11354bca531414db30dc5))
* **tests:** name cluster-scoped secret stores in the AKS smoke test ([#3407](https://github.com/paruff/fawkes/issues/3407)) ([14c31c5](https://github.com/paruff/fawkes/commit/14c31c5039a4514910215f8aa9212368bdcd4c6b))
* **tests:** only Fawkes module sources must pin a release tag ([#3412](https://github.com/paruff/fawkes/issues/3412)) ([d0b7567](https://github.com/paruff/fawkes/commit/d0b75674d302e331d34aa285f299219900fa2e94))


### Docs

* **agents:** fix stale references in agent and ADR skill text ([#3438](https://github.com/paruff/fawkes/issues/3438)) ([da37080](https://github.com/paruff/fawkes/commit/da37080de712bdd4facbc65c02eafb4a02e1649e))
* **ai-sdlc:** note the stray cosign key for the OpenBao fresh start ([#3433](https://github.com/paruff/fawkes/issues/3433)) ([6d2caae](https://github.com/paruff/fawkes/commit/6d2caae443274384d4a597d26d04ccc025874fe7))
* **ai-sdlc:** plan the OpenBao fresh start on k3s-lan and AKS ([#3434](https://github.com/paruff/fawkes/issues/3434)) ([b0ca064](https://github.com/paruff/fawkes/commit/b0ca0645f723a37f9f8dbd3a82c009050b7a8218))
* **ai-sdlc:** proposed journey names for make targets ([#3401](https://github.com/paruff/fawkes/issues/3401)) ([fe49803](https://github.com/paruff/fawkes/commit/fe498031cb4892161cb8b39da2eabf281a96593c))
* **azure:** build the adopter AKS example from the current modules ([#3408](https://github.com/paruff/fawkes/issues/3408)) ([4bbff5d](https://github.com/paruff/fawkes/commit/4bbff5d59f4658da93b1143c7bcc9e6e438f1890))
* **dev:** name Trivy, not tfsec, as the Terraform security scan ([#3394](https://github.com/paruff/fawkes/issues/3394)) ([02ec641](https://github.com/paruff/fawkes/commit/02ec64101d1752b1d81fa881dff13e1c818e0d29))
* **how-to:** rotate a secret in OpenBao, not Vault ([#3379](https://github.com/paruff/fawkes/issues/3379)) ([051262b](https://github.com/paruff/fawkes/commit/051262bcc889c29b353429c3d024add6c6816f6f)), closes [#2530](https://github.com/paruff/fawkes/issues/2530)
* **infra:** name Trivy, not tfsec, in module READMEs and inventory ([#3395](https://github.com/paruff/fawkes/issues/3395)) ([a319284](https://github.com/paruff/fawkes/commit/a319284a6728c2aaa29d775b2db62eb10c6e5766))
* **runbooks:** operate OpenBao, not Vault, in two runbooks ([#3388](https://github.com/paruff/fawkes/issues/3388)) ([74983a2](https://github.com/paruff/fawkes/commit/74983a236c2e0415b5ae487890f7c175a41a6016))
* **security:** replace Vault with OpenBao in five READMEs and how-tos ([#3385](https://github.com/paruff/fawkes/issues/3385)) ([8142d89](https://github.com/paruff/fawkes/commit/8142d89cc6f1188fd5032716a06575c289179306))
* **status:** plan every nightly suite on the status page ([#3417](https://github.com/paruff/fawkes/issues/3417)) ([#3422](https://github.com/paruff/fawkes/issues/3422)) ([b9cb073](https://github.com/paruff/fawkes/commit/b9cb073024899ae7fd7885c23fa9efb0049fd98d))


### Chores

* **azure:** remove the unused aks, vnet and kubernetes-cluster modules ([#3406](https://github.com/paruff/fawkes/issues/3406)) ([117b00f](https://github.com/paruff/fawkes/commit/117b00ff72c71d67aefc76581cb57c7f24f23009))
* **ci:** move the Helm CLI to v4.3.3 in CI and the Brewfile ([#3392](https://github.com/paruff/fawkes/issues/3392)) ([0c08358](https://github.com/paruff/fawkes/commit/0c08358d9790ea91a8857476606d195214bbd3c5))
* **ci:** pin Terraform 1.17.3 and guard TF_VERSION ([#3397](https://github.com/paruff/fawkes/issues/3397)) ([02fc73b](https://github.com/paruff/fawkes/commit/02fc73bec66c213703453c3fff2d86c9802c8544))
* **ci:** stop running tfsec; Trivy is the IaC scan ([#3389](https://github.com/paruff/fawkes/issues/3389)) ([664e7d8](https://github.com/paruff/fawkes/commit/664e7d8ae98b51892ab38f29335dd29b4b2e5884))
* **deps-dev:** bump the typescript-eslint group ([#3387](https://github.com/paruff/fawkes/issues/3387)) ([2aab559](https://github.com/paruff/fawkes/commit/2aab5597c0f251a362b2d8056350a96a2c7d612e))
* **harness:** apply the 2026-12-21 retrospective fixes ([#3435](https://github.com/paruff/fawkes/issues/3435)) ([04a45e1](https://github.com/paruff/fawkes/commit/04a45e131f3b28df9c108b0819e846d1ac0967a1))
* **scripts:** delete validate-issue-109.sh and its make target ([#3399](https://github.com/paruff/fawkes/issues/3399)) ([b7b5a3f](https://github.com/paruff/fawkes/commit/b7b5a3fabce2ca530288b8501fc008a82528bbcd))
* **smart-alerting:** update image tag to 5170f6c ([#3364](https://github.com/paruff/fawkes/issues/3364)) ([12e8eac](https://github.com/paruff/fawkes/commit/12e8eac41b9807c5d00099a3ce9f6b0816851e88))
* **tooling:** drop tfsec from Brewfile, tools check and docs ([#3391](https://github.com/paruff/fawkes/issues/3391)) ([6446595](https://github.com/paruff/fawkes/commit/6446595a38ba26826c3b107b4d52ad45318b9ae7))

## [0.3.168](https://github.com/paruff/fawkes/compare/v0.3.167...v0.3.168) (2026-12-20)


### Added

* **agents:** add the seven sdlc process commands ([#3182](https://github.com/paruff/fawkes/issues/3182)) ([#3190](https://github.com/paruff/fawkes/issues/3190)) ([602d757](https://github.com/paruff/fawkes/commit/602d757b28d0ad6c5d6cd160cc4af616f05d67b6))
* **agents:** check agent and command frontmatter boundaries ([#3182](https://github.com/paruff/fawkes/issues/3182)) ([#3188](https://github.com/paruff/fawkes/issues/3188)) ([d13eaea](https://github.com/paruff/fawkes/commit/d13eaea7937bd8dc4ded85153e47336ff5ac8528))
* **agents:** enforce each agent's write scope in Claude Code ([#3182](https://github.com/paruff/fawkes/issues/3182)) ([#3191](https://github.com/paruff/fawkes/issues/3191)) ([6510ec3](https://github.com/paruff/fawkes/commit/6510ec372af2d77695a527f391d9c3cf4060de4e))
* **agents:** give the four agents write boundaries and mount them ([#3182](https://github.com/paruff/fawkes/issues/3182)) ([#3189](https://github.com/paruff/fawkes/issues/3189)) ([05e933c](https://github.com/paruff/fawkes/commit/05e933c9314a9c206c53755e772f4d31c1ddc856))
* **argocd:** add a Dex test login on the dev clusters, installed by ignite ([#3357](https://github.com/paruff/fawkes/issues/3357)) ([a1ae284](https://github.com/paruff/fawkes/commit/a1ae284aae0bc56edfc945eef209d69b0cb41b49))
* **azure:** add a throwaway-cluster spike for moving AKS to the AVM module ([#3328](https://github.com/paruff/fawkes/issues/3328)) ([0c78578](https://github.com/paruff/fawkes/commit/0c785780b3767c4b4182406ea07ccfd6fe36b0b1))
* **backstage:** let the plane token read TechDocs ([#3211](https://github.com/paruff/fawkes/issues/3211)) ([5a9d93c](https://github.com/paruff/fawkes/commit/5a9d93c6c2b1d86d9cd15b52a9ddd9adf40ab30c))
* **backstage:** serve Backstage over HTTPS at backstage.platform.ufawkes.dev ([#2629](https://github.com/paruff/fawkes/issues/2629)) ([#3171](https://github.com/paruff/fawkes/issues/3171)) ([c0ec6c2](https://github.com/paruff/fawkes/commit/c0ec6c27b47a11cb7a2d9fd34e86e401da6a2274))
* **board-sync:** blocked makes a native blocked-by link ([#3268](https://github.com/paruff/fawkes/issues/3268)) ([908f46b](https://github.com/paruff/fawkes/commit/908f46bab8e91bcc2997e01c04d21931a536b9d3)), closes [#3264](https://github.com/paruff/fawkes/issues/3264)
* **chaos:** schedule a daily pod-kill in staging ([#1805](https://github.com/paruff/fawkes/issues/1805)) ([#3167](https://github.com/paruff/fawkes/issues/3167)) ([4237c00](https://github.com/paruff/fawkes/commit/4237c0099b72c1be0de7c80baa78cab19a8be31e))
* **chaos:** sync the pod-kill Schedule with Argo CD ([#1805](https://github.com/paruff/fawkes/issues/1805)) ([#3169](https://github.com/paruff/fawkes/issues/3169)) ([f52498e](https://github.com/paruff/fawkes/commit/f52498eb93604f4a060671e8c9c13ba2a1e44bce))
* **dora:** subtract canary syncs and runs from the DORA rules ([#3057](https://github.com/paruff/fawkes/issues/3057)) ([#3101](https://github.com/paruff/fawkes/issues/3101)) ([19bd4a2](https://github.com/paruff/fawkes/commit/19bd4a2c4a80fe5b6671cdfdb4ba41d21d3bca53))
* **golden-paths:** deploy nodejs-fawkes-path through the ApplicationSet ([#2992](https://github.com/paruff/fawkes/issues/2992)) ([#3200](https://github.com/paruff/fawkes/issues/3200)) ([734ff4f](https://github.com/paruff/fawkes/commit/734ff4f168d7e28dc306ae26d37514d28dfdfad2))
* **infra:** adopter Terraform roots pinned to a release tag ([#2353](https://github.com/paruff/fawkes/issues/2353)) ([#3042](https://github.com/paruff/fawkes/issues/3042)) ([96e1b4e](https://github.com/paruff/fawkes/commit/96e1b4ef760509e1907a4c0fb0dffab5a5f6c371))
* **infra:** keep three AKS user nodes so the cluster can lose one ([#3297](https://github.com/paruff/fawkes/issues/3297)) ([e1c65a0](https://github.com/paruff/fawkes/commit/e1c65a0fa6255296ca1233301e852d608f9d1d1c))
* **kyverno:** a read-only ghcr credential for signature checks ([#3058](https://github.com/paruff/fawkes/issues/3058)) ([#3293](https://github.com/paruff/fawkes/issues/3293)) ([4b91f68](https://github.com/paruff/fawkes/commit/4b91f68994b392228b39963e03399bd9a7d3f56e))
* **make:** hooks-env builds the venv the hooks need ([#3106](https://github.com/paruff/fawkes/issues/3106)) ([01a4dce](https://github.com/paruff/fawkes/commit/01a4dce04ebe92cd50788bb72d415f6fe869ae73))
* **platform:** a staging and a prod Application per golden path ([#3053](https://github.com/paruff/fawkes/issues/3053)) ([#3115](https://github.com/paruff/fawkes/issues/3115)) ([7aaf713](https://github.com/paruff/fawkes/commit/7aaf7134d99105bc92cd2fb0e908309af17db284))
* **platform:** deploy the Kyverno engine on every cluster ([#3058](https://github.com/paruff/fawkes/issues/3058)) ([#3259](https://github.com/paruff/fawkes/issues/3259)) ([5b64754](https://github.com/paruff/fawkes/commit/5b647542c96aa50733ff031133979492bff7a9a9))
* **platform:** deploy the signature policy alone, in Audit ([#3058](https://github.com/paruff/fawkes/issues/3058)) ([#3289](https://github.com/paruff/fawkes/issues/3289)) ([b71c74e](https://github.com/paruff/fawkes/commit/b71c74eec52c4bf0177154699e83dd3560253712))
* **policies:** verify golden-path image signatures in Audit ([#3058](https://github.com/paruff/fawkes/issues/3058)) ([#3286](https://github.com/paruff/fawkes/issues/3286)) ([377b803](https://github.com/paruff/fawkes/commit/377b803bb7f9b0a6567c560e0e18d4d885a98d91))
* **review:** cap agent review at three rounds ([#3183](https://github.com/paruff/fawkes/issues/3183)) ([#3194](https://github.com/paruff/fawkes/issues/3194)) ([f1076e7](https://github.com/paruff/fawkes/commit/f1076e7da89d7ec8d06215dceedada662d76d164))
* **review:** derive the review tier and own High-tier paths ([#3183](https://github.com/paruff/fawkes/issues/3183)) ([#3193](https://github.com/paruff/fawkes/issues/3193)) ([fdda77f](https://github.com/paruff/fawkes/commit/fdda77ff8582e9a2eb51f0e15257277edee5b20c))
* **review:** score the reviewer on past misses ([#3183](https://github.com/paruff/fawkes/issues/3183)) ([#3195](https://github.com/paruff/fawkes/issues/3195)) ([efc1ab3](https://github.com/paruff/fawkes/commit/efc1ab32e40db34dd4f5a690999a551f65294214))
* **score-transformer:** generate an hpa from the autoscaling extension ([#3233](https://github.com/paruff/fawkes/issues/3233)) ([63a009e](https://github.com/paruff/fawkes/commit/63a009ee45579e7f3f46543ab91d254780435ae3))
* **score-transformer:** map database, cache and secret values ([#3231](https://github.com/paruff/fawkes/issues/3231)) ([05d24df](https://github.com/paruff/fawkes/commit/05d24df7b832feb73b0e8bb56c9056085872b24a)), closes [#2718](https://github.com/paruff/fawkes/issues/2718)
* **score-transformer:** mount volume resources in the deployment ([#3232](https://github.com/paruff/fawkes/issues/3232)) ([3b07b4f](https://github.com/paruff/fawkes/commit/3b07b4f92d56b6a79dbc9a353f0b66afe209e3aa)), closes [#2718](https://github.com/paruff/fawkes/issues/2718)
* **scripts:** add --expect-sha to the delivery plane (B0a step 2) ([#3073](https://github.com/paruff/fawkes/issues/3073)) ([b7c6ef4](https://github.com/paruff/fawkes/commit/b7c6ef4a9533649115bb3c97c936f2c1e967b120))
* **scripts:** add --expect-sha to the security and dora planes (B0a step 3) ([#3074](https://github.com/paruff/fawkes/issues/3074)) ([7f03d84](https://github.com/paruff/fawkes/commit/7f03d84f08d1d3927175738953a1f5ac21713625))
* **scripts:** admission check for the signature policy ([#3058](https://github.com/paruff/fawkes/issues/3058)) ([#3291](https://github.com/paruff/fawkes/issues/3291)) ([426d7bb](https://github.com/paruff/fawkes/commit/426d7bb792591cc178cdd7f182a3a44a0a3a4b06))
* **scripts:** list AKS images with high or critical findings ([#3054](https://github.com/paruff/fawkes/issues/3054)) ([#3108](https://github.com/paruff/fawkes/issues/3108)) ([c9b9e5f](https://github.com/paruff/fawkes/commit/c9b9e5fce49136117d9ad50ac12e985b08e4f947))
* **scripts:** name the golden path the planes check by one variable ([#3206](https://github.com/paruff/fawkes/issues/3206)) ([e6f2261](https://github.com/paruff/fawkes/commit/e6f2261ea672a4875f2716360ac13b093da13504))
* **scripts:** test only the named services in coverage-services.sh ([#3276](https://github.com/paruff/fawkes/issues/3276)) ([8241b8d](https://github.com/paruff/fawkes/commit/8241b8daefed379d10af489061ccc50b2a7f451f))
* **scripts:** the LAN release gate requires a list of apps ([#3150](https://github.com/paruff/fawkes/issues/3150)) ([#3262](https://github.com/paruff/fawkes/issues/3262)) ([0b804e5](https://github.com/paruff/fawkes/commit/0b804e5e1d26d2e32b4dfbe4cfe4ebfcf483ac6a))
* **security:** dated acceptance list read by aks-image-findings.sh ([#3214](https://github.com/paruff/fawkes/issues/3214)) ([1ef5ca0](https://github.com/paruff/fawkes/commit/1ef5ca0f715d6b71246a9732dd65b836e815dffd))
* **tekton:** accept Node.js Paketo findings until 2027-01-31 ([#3220](https://github.com/paruff/fawkes/issues/3220)) ([#3267](https://github.com/paruff/fawkes/issues/3267)) ([6d09f0c](https://github.com/paruff/fawkes/commit/6d09f0c1f9f530554d2ee27cba903d9f48411754))
* **tekton:** add a Buildpacks build Task to replace kaniko ([#3116](https://github.com/paruff/fawkes/issues/3116)) ([#3219](https://github.com/paruff/fawkes/issues/3219)) ([1079967](https://github.com/paruff/fawkes/commit/1079967e31904811cd9d49545520409ac1e86ca8))
* **tekton:** build Java golden path services with Buildpacks ([#3220](https://github.com/paruff/fawkes/issues/3220)) ([#3283](https://github.com/paruff/fawkes/issues/3283)) ([2b10ddc](https://github.com/paruff/fawkes/commit/2b10ddc0f002973be4e22bbbbcd813bd72032549))
* **tekton:** build Node.js golden path services with Buildpacks ([#3220](https://github.com/paruff/fawkes/issues/3220)) ([#3266](https://github.com/paruff/fawkes/issues/3266)) ([e8fca4f](https://github.com/paruff/fawkes/commit/e8fca4f38cb8af5e7c62c09b892c8f2b6332d9d1))
* **tekton:** build the Python golden path with Buildpacks ([#3220](https://github.com/paruff/fawkes/issues/3220)) ([#3226](https://github.com/paruff/fawkes/issues/3226)) ([10d6271](https://github.com/paruff/fawkes/commit/10d6271ca977aa4aeb28f5214b637edb735886b5))
* **tekton:** fail the sync when a scripted TaskRun can't run ([#3223](https://github.com/paruff/fawkes/issues/3223)) ([#3224](https://github.com/paruff/fawkes/issues/3224)) ([f8b262c](https://github.com/paruff/fawkes/commit/f8b262c2f23e8198cfaeab567a0df7053f612597))
* **tekton:** prune old PipelineRuns and their disks ([#3223](https://github.com/paruff/fawkes/issues/3223)) ([#3225](https://github.com/paruff/fawkes/issues/3225)) ([04d4818](https://github.com/paruff/fawkes/commit/04d48184e3aa104337bc4be49733a0af1707a357))
* **tekton:** serve the GitHub push webhook over TLS at hooks.platform.ufawkes.dev ([#3071](https://github.com/paruff/fawkes/issues/3071)) ([2caf94f](https://github.com/paruff/fawkes/commit/2caf94f2122237cb563480c3ff26a7d136da8465))
* **tekton:** the golden-path pipeline takes nodejs as a language ([#2992](https://github.com/paruff/fawkes/issues/2992)) ([#3091](https://github.com/paruff/fawkes/issues/3091)) ([e9ae187](https://github.com/paruff/fawkes/commit/e9ae187591dd4148fdf945a71e0c2f04045714ef))
* **tekton:** trigger the golden path on a push to nodejs-fawkes-path ([#2992](https://github.com/paruff/fawkes/issues/2992)) ([#3092](https://github.com/paruff/fawkes/issues/3092)) ([3719209](https://github.com/paruff/fawkes/commit/371920952c67d77925d7f2035d27fd01fadd0fa6))
* **templates:** gitops overlays pull with the ghcr-pull secret ([#3311](https://github.com/paruff/fawkes/issues/3311)) ([400c952](https://github.com/paruff/fawkes/commit/400c95229c089b434239e1f940c69efe80824743))
* **templates:** python-service also creates its gitops repo ([#3309](https://github.com/paruff/fawkes/issues/3309)) ([65f8df1](https://github.com/paruff/fawkes/commit/65f8df13cc87c26b871a198890b8f22a1d68cea0)), closes [#2599](https://github.com/paruff/fawkes/issues/2599)
* **templates:** python-service opens its golden-path config PR ([#3310](https://github.com/paruff/fawkes/issues/3310)) ([cb35d5c](https://github.com/paruff/fawkes/commit/cb35d5c1313960c88c63f4c6b8fae37e5f2111a2))
* **templates:** ready the skeletons for a Buildpacks build ([#3220](https://github.com/paruff/fawkes/issues/3220)) ([#3221](https://github.com/paruff/fawkes/issues/3221)) ([22e5477](https://github.com/paruff/fawkes/commit/22e5477d2e6863aa3377cb23dcc54292ff093cf1))
* **templates:** trace nodejs and java services; java on Spring Boot 4.2.0 ([#3210](https://github.com/paruff/fawkes/issues/3210)) ([76e9da8](https://github.com/paruff/fawkes/commit/76e9da8f7bdbae5fec3be36df22f96b0f8d0aacf))
* **tooling:** add detect-drift.sh for platform/bootstrap drift detection (OC-7) ([#2694](https://github.com/paruff/fawkes/issues/2694)) ([f3e08de](https://github.com/paruff/fawkes/commit/f3e08de656d5a0c43906e6b57d9455281845bf75))


### Fixed

* **azure:** keep dev cluster values in git and never apply infra/azure from CI ([#3306](https://github.com/paruff/fawkes/issues/3306)) ([c40f4bb](https://github.com/paruff/fawkes/commit/c40f4bb462146f96212578e8dcb4d792ad759199))
* **azure:** reject IPv6 addresses in the AKS spike's authorized ranges ([#3338](https://github.com/paruff/fawkes/issues/3338)) ([5cc54e3](https://github.com/paruff/fawkes/commit/5cc54e3436d272d89a6a827101260fc4af080256))
* **backstage:** pull the public Ingress until the image is patched ([#2375](https://github.com/paruff/fawkes/issues/2375)) ([#3201](https://github.com/paruff/fawkes/issues/3201)) ([9b69e31](https://github.com/paruff/fawkes/commit/9b69e319d951a5b137755d35bc288c97abe5b6e7))
* **backstage:** restart a pod whose backend never becomes ready ([#3305](https://github.com/paruff/fawkes/issues/3305)) ([81c4620](https://github.com/paruff/fawkes/commit/81c4620a5e16ab8d02a235f845f2d2555e369895))
* **chaos-mesh:** bump chart to 2.8.10 on ghcr.io images ([#3054](https://github.com/paruff/fawkes/issues/3054)) ([#3132](https://github.com/paruff/fawkes/issues/3132)) ([62a3e12](https://github.com/paruff/fawkes/commit/62a3e12d624f58a7e1c9e16d44bf3bc1140c05ce))
* **chaos:** point the experiments at staging, the fawkes copy is gone ([#1805](https://github.com/paruff/fawkes/issues/1805)) ([#3166](https://github.com/paruff/fawkes/issues/3166)) ([e87dcd8](https://github.com/paruff/fawkes/commit/e87dcd8b86a496ed59e66d7491dee5a45c976583))
* **ci:** AKS terraform jobs install terraform without the node wrapper ([#3049](https://github.com/paruff/fawkes/issues/3049)) ([#3096](https://github.com/paruff/fawkes/issues/3096)) ([88a78cf](https://github.com/paruff/fawkes/commit/88a78cf2da3d6475d00fab5a0dc19974a4359845))
* **delivery:** wait before the first canary measurement ([#3204](https://github.com/paruff/fawkes/issues/3204)) ([#3212](https://github.com/paruff/fawkes/issues/3212)) ([da07777](https://github.com/paruff/fawkes/commit/da077774881fa247d6d0897c7096cba6ebd6aa95))
* **devex:** alert on emitted space metrics and drop alias rules ([#3249](https://github.com/paruff/fawkes/issues/3249)) ([83154fe](https://github.com/paruff/fawkes/commit/83154fea4bcb2e144ee58f53233e8f3c7515e392)), closes [#2848](https://github.com/paruff/fawkes/issues/2848)
* **devex:** load the DevEx alerts as a PrometheusRule ([#3272](https://github.com/paruff/fawkes/issues/3272)) ([04fa45f](https://github.com/paruff/fawkes/commit/04fa45fedcff6df365f48a74203ca3d0e2117c42)), closes [#2848](https://github.com/paruff/fawkes/issues/2848)
* **devex:** query emitted space metrics and drop the team filter ([#3248](https://github.com/paruff/fawkes/issues/3248)) ([18cc319](https://github.com/paruff/fawkes/commit/18cc31969518993d7834404fdd4fffa16121a477)), closes [#2848](https://github.com/paruff/fawkes/issues/2848)
* **dora-metrics:** query release PRs only, so the 500 limit is not hit ([#3152](https://github.com/paruff/fawkes/issues/3152)) ([#3153](https://github.com/paruff/fawkes/issues/3153)) ([2ecdad6](https://github.com/paruff/fawkes/commit/2ecdad69baa9cc10e98c0cc84c812788719c0c43))
* **drift:** compare Git with the cluster using reads only ([#3156](https://github.com/paruff/fawkes/issues/3156)) ([#3157](https://github.com/paruff/fawkes/issues/3157)) ([93feebd](https://github.com/paruff/fawkes/commit/93feebd4abff6729228c13d7ae1d0b16fe35e8cd))
* **golden-paths:** let each AppProject create its own Namespace ([#3053](https://github.com/paruff/fawkes/issues/3053)) ([#3161](https://github.com/paruff/fawkes/issues/3161)) ([064bf5f](https://github.com/paruff/fawkes/commit/064bf5fff45fb382c32f6287907709510d2a0c9d))
* **golden-paths:** rename env list key to overlay, path clashed with git ([#3053](https://github.com/paruff/fawkes/issues/3053)) ([#3160](https://github.com/paruff/fawkes/issues/3160)) ([2415276](https://github.com/paruff/fawkes/commit/2415276e280ef55a9014cadb18d85070b8482de8))
* **hooks:** pytest pre-push hook finds the main checkout's venv ([#3068](https://github.com/paruff/fawkes/issues/3068)) ([168261b](https://github.com/paruff/fawkes/commit/168261b8dc0549d397688c702ecca4c7e44450fd))
* **hooks:** secret gate finds its script and scans add-and-commit ([#3278](https://github.com/paruff/fawkes/issues/3278)) ([a3d850b](https://github.com/paruff/fawkes/commit/a3d850b4f94d0a7250a713a019ad135a6f8ffc22)), closes [#2509](https://github.com/paruff/fawkes/issues/2509)
* **ignite:** keep Argo CD's Terraform state per cluster ([#3360](https://github.com/paruff/fawkes/issues/3360)) ([46de590](https://github.com/paruff/fawkes/commit/46de590cc607d215bfb8a0d8bbbafbdc3947de6f))
* **infra:** give Argo CD Dex 512Mi so it starts on AKS ([#3052](https://github.com/paruff/fawkes/issues/3052)) ([#3111](https://github.com/paruff/fawkes/issues/3111)) ([581521d](https://github.com/paruff/fawkes/commit/581521ddaff31d26289e64f865b0bb188403da8b))
* **infra:** turn off the Argo CD admin password login on AKS ([#3052](https://github.com/paruff/fawkes/issues/3052)) ([#3103](https://github.com/paruff/fawkes/issues/3103)) ([2208343](https://github.com/paruff/fawkes/commit/2208343c1bb117c20276bcee7dca46c19e98cd08))
* **kyverno:** keep generate policies off platform namespaces ([#3250](https://github.com/paruff/fawkes/issues/3250)) ([aec3b38](https://github.com/paruff/fawkes/commit/aec3b38dd85b452e6e2cbba2a0580cfba4c8bc74)), closes [#2520](https://github.com/paruff/fawkes/issues/2520)
* **make:** pre-commit-setup works on macOS and installs the pin ([#3056](https://github.com/paruff/fawkes/issues/3056)) ([e689e9e](https://github.com/paruff/fawkes/commit/e689e9e4c3030f3fd3df6b591242545af64761e5))
* **observability:** remove unapplied duplicate ServiceMonitor copy ([#3235](https://github.com/paruff/fawkes/issues/3235)) ([81dc60f](https://github.com/paruff/fawkes/commit/81dc60f5d2f82936aebde63371301778f13513c1))
* **platform:** close the space-metrics and smart-alerting Ingresses ([#3052](https://github.com/paruff/fawkes/issues/3052)) ([#3260](https://github.com/paruff/fawkes/issues/3260)) ([9d2eaed](https://github.com/paruff/fawkes/commit/9d2eaeda97288ece5b700f441ec64eec27b8b2f1))
* **platform:** lower idle CPU requests to ease KubeCPUOvercommit ([#3295](https://github.com/paruff/fawkes/issues/3295)) ([c4a13f1](https://github.com/paruff/fawkes/commit/c4a13f151f253bc511d5b4594b732f68b3dfd3e6))
* **platform:** lower smart-alerting, Loki and Tempo CPU requests ([#3296](https://github.com/paruff/fawkes/issues/3296)) ([44b3f1f](https://github.com/paruff/fawkes/commit/44b3f1f370f166afaef69dcec990398342403d1b))
* **platform:** Tekton control plane no longer tolerates Spot nodes ([#3069](https://github.com/paruff/fawkes/issues/3069)) ([65d6932](https://github.com/paruff/fawkes/commit/65d69324407342724bd061737fd8806ee88cadc1))
* **policies:** stop writing Vault annotations nothing reads ([#3298](https://github.com/paruff/fawkes/issues/3298)) ([1d16e11](https://github.com/paruff/fawkes/commit/1d16e119bb466b1e06fb76005935836fa76aad6e))
* **policies:** tag-referenced golden-path images are not a digest failure ([#3058](https://github.com/paruff/fawkes/issues/3058)) ([#3304](https://github.com/paruff/fawkes/issues/3304)) ([260f28d](https://github.com/paruff/fawkes/commit/260f28db3a0a55b8a997e24a353321dcd1a5572d))
* **prometheus:** bump Grafana image to 13.4.0 ([#3054](https://github.com/paruff/fawkes/issues/3054)) ([#3130](https://github.com/paruff/fawkes/issues/3130)) ([27e4031](https://github.com/paruff/fawkes/commit/27e4031690235ae822b85019dbca09ad70b3795e))
* **prometheus:** stop AKS control-plane and throttling alert noise ([#3292](https://github.com/paruff/fawkes/issues/3292)) ([28ea183](https://github.com/paruff/fawkes/commit/28ea18312032d40e15e8488ba923361e5f2ecf8f))
* remediate 17 audit findings + code-review fixes ([#3263](https://github.com/paruff/fawkes/issues/3263)) ([f6116d3](https://github.com/paruff/fawkes/commit/f6116d38aec31d0a0846c1f69a7e62870c01f06d))
* **scripts:** aks-image-findings scans images from the registry ([#3054](https://github.com/paruff/fawkes/issues/3054)) ([#3137](https://github.com/paruff/fawkes/issues/3137)) ([0343c7c](https://github.com/paruff/fawkes/commit/0343c7caa316125519d0c714f4f62e4a1af05212))
* **scripts:** AT-BETA-04 SSO validation checks what the cluster really runs ([#3052](https://github.com/paruff/fawkes/issues/3052)) ([#3287](https://github.com/paruff/fawkes/issues/3287)) ([9fc03ec](https://github.com/paruff/fawkes/commit/9fc03eca3227366ff8918769a09473b510bb8015))
* **scripts:** devportal check finds the run and catalog name ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#3110](https://github.com/paruff/fawkes/issues/3110)) ([d61326a](https://github.com/paruff/fawkes/commit/d61326a8f469935b3b83d339f3ab32da8cb14682))
* **scripts:** find the AKS user pool at the module's address on destroy ([#3350](https://github.com/paruff/fawkes/issues/3350)) ([6e4105b](https://github.com/paruff/fawkes/commit/6e4105bfcce814d7b0f49ed4d1b0ec93e14c73a0))
* **scripts:** helper source no longer fails under set -e ([#2992](https://github.com/paruff/fawkes/issues/2992)) ([#3209](https://github.com/paruff/fawkes/issues/3209)) ([f7e0473](https://github.com/paruff/fawkes/commit/f7e0473542e2fd9ddbb509dd4202ee00064c61fd))
* **scripts:** planes wait for the port-forward, not a fixed 3 seconds ([#3070](https://github.com/paruff/fawkes/issues/3070)) ([9be671e](https://github.com/paruff/fawkes/commit/9be671e712e9efc4375122eb7043bf606150406b))
* **scripts:** print pytest output when a service's tests fail ([#3065](https://github.com/paruff/fawkes/issues/3065)) ([a55c7a0](https://github.com/paruff/fawkes/commit/a55c7a0fb042279cce7817b9832fa6cf7f021033))
* **scripts:** secret validator runs on bash 3.2 (macOS) ([#3285](https://github.com/paruff/fawkes/issues/3285)) ([62acb69](https://github.com/paruff/fawkes/commit/62acb695113c7e686dc75d5dc05a3b9006296752))
* **security:** generate the SonarQube monitoring passcode per cluster ([#3261](https://github.com/paruff/fawkes/issues/3261)) ([6c5b0ec](https://github.com/paruff/fawkes/commit/6c5b0ec5cc817fcef1d4846c7f2d79366edc8ab9))
* **services:** harden auth, persistence, and input limits ([#3337](https://github.com/paruff/fawkes/issues/3337)) ([edc2c34](https://github.com/paruff/fawkes/commit/edc2c345702059785b0a6624115a6532c9d37dd4))
* **smart-alerting:** bump Valkey to 9.2.2 ([#3054](https://github.com/paruff/fawkes/issues/3054)) ([#3131](https://github.com/paruff/fawkes/issues/3131)) ([4a07063](https://github.com/paruff/fawkes/commit/4a0706378047924ec7f35f0b7ade1f9b1e60d8a5))
* **smart-alerting:** issue the .local certificate from the internal issuer ([#3134](https://github.com/paruff/fawkes/issues/3134)) ([#3139](https://github.com/paruff/fawkes/issues/3139)) ([64fa9a3](https://github.com/paruff/fawkes/commit/64fa9a37040b8c5204496d56345757f99be6d31d))
* **smart-alerting:** upgrade Debian packages so the publish scan passes ([#3307](https://github.com/paruff/fawkes/issues/3307)) ([9c9b852](https://github.com/paruff/fawkes/commit/9c9b8520f041b10125af1a9a40a85121d62b13b0))
* **space-metrics:** clear image CVEs with fastapi 0.136.0, drop pip ([#3146](https://github.com/paruff/fawkes/issues/3146)) ([710a9f6](https://github.com/paruff/fawkes/commit/710a9f621990d2750ea31290afaa4f05eaf68ba2))
* **space-metrics:** export no health score when there is no data ([#3290](https://github.com/paruff/fawkes/issues/3290)) ([521db47](https://github.com/paruff/fawkes/commit/521db47a7787f7d45970f46e4f085de396537e16))
* **space-metrics:** rebuild on python 3.13.15 with OS updates ([#3054](https://github.com/paruff/fawkes/issues/3054)) ([#3112](https://github.com/paruff/fawkes/issues/3112)) ([2d3b638](https://github.com/paruff/fawkes/commit/2d3b638184730221dd81411c60294541708658a5))
* **tekton:** accept the setuptools that pip vendors until 2027-03-31 ([#3220](https://github.com/paruff/fawkes/issues/3220)) ([#3252](https://github.com/paruff/fawkes/issues/3252)) ([ea5469e](https://github.com/paruff/fawkes/commit/ea5469eb263bf0f0b719d524ee579670c23a5a2e))
* **tekton:** builder 0.0.249 and no runtime cert helper in Python images ([#3220](https://github.com/paruff/fawkes/issues/3220)) ([#3251](https://github.com/paruff/fawkes/issues/3251)) ([6f0dca0](https://github.com/paruff/fawkes/commit/6f0dca083f51cccd14b35a520dc0e6ff67c112b3))
* **tekton:** bump alpine/git to v2.56.1 ([#3054](https://github.com/paruff/fawkes/issues/3054)) ([#3213](https://github.com/paruff/fawkes/issues/3213)) ([b4dc9d9](https://github.com/paruff/fawkes/commit/b4dc9d998e18b5f3d5b18cd56f0133dbed37fbb4))
* **tekton:** bump python slim to 3.13.18 in pipelines ([#3116](https://github.com/paruff/fawkes/issues/3116)) ([#3216](https://github.com/paruff/fawkes/issues/3216)) ([28ae881](https://github.com/paruff/fawkes/commit/28ae8814a9de3e4c6717dd68455de58551eeedce))
* **tekton:** bump sonar-scanner-cli to 12.5 in pipelines ([#3116](https://github.com/paruff/fawkes/issues/3116)) ([#3217](https://github.com/paruff/fawkes/issues/3217)) ([02a98fc](https://github.com/paruff/fawkes/commit/02a98fce7caa72d1c087efbea76729f061730835))
* **tekton:** give the image scan the build's registry credentials ([#3275](https://github.com/paruff/fawkes/issues/3275)) ([d55c438](https://github.com/paruff/fawkes/commit/d55c438983a0712f642aeb007f82e098225bdc26))
* **tekton:** newer Buildpacks builder and Python 3.13 for the golden path ([#3220](https://github.com/paruff/fawkes/issues/3220)) ([#3227](https://github.com/paruff/fawkes/issues/3227)) ([837dd15](https://github.com/paruff/fawkes/commit/837dd1544aa4d2f424eccbc4fbff8abf43111af4))
* **tekton:** preview Task pulls kubectl from alpine/k8s ([#3330](https://github.com/paruff/fawkes/issues/3330)) ([676262d](https://github.com/paruff/fawkes/commit/676262d9074f31531fae94a32be3ec2cef315926))
* **tekton:** remove the plain-HTTP webhook route on the bare IP ([#3055](https://github.com/paruff/fawkes/issues/3055)) ([#3075](https://github.com/paruff/fawkes/issues/3075)) ([ce374a7](https://github.com/paruff/fawkes/commit/ce374a71db406032de2e126a8ce87dbdc9e891ed))
* **tekton:** replace the 2022 shell image with busybox 1.38.0 ([#3116](https://github.com/paruff/fawkes/issues/3116)) ([#3218](https://github.com/paruff/fawkes/issues/3218)) ([eed99bc](https://github.com/paruff/fawkes/commit/eed99bc1cec3bdd9372f237d4582939eed05c672))
* **tekton:** undo the busybox shell image, which runs as root ([#3116](https://github.com/paruff/fawkes/issues/3116)) ([#3222](https://github.com/paruff/fawkes/issues/3222)) ([a39732f](https://github.com/paruff/fawkes/commit/a39732f768b40386a5069189e023d9c1b28aeb22))
* **templates:** give the nodejs skeleton an ESLint 9 flat config ([#2992](https://github.com/paruff/fawkes/issues/2992)) ([#3202](https://github.com/paruff/fawkes/issues/3202)) ([268a25a](https://github.com/paruff/fawkes/commit/268a25aae20a83251ea98bb0c428634951e1c652))
* **templates:** scan private scaffolded repos for vulnerabilities ([#3215](https://github.com/paruff/fawkes/issues/3215)) ([f31d317](https://github.com/paruff/fawkes/commit/f31d317077a007c9d0627e5af9fe91ab738f1271))
* **test:** stop the anomaly-detection flake that reddened main ([#3064](https://github.com/paruff/fawkes/issues/3064)) ([7ad8b05](https://github.com/paruff/fawkes/commit/7ad8b05e2da676d2abaae1c2c3477a54b6cd5bf6))
* **unleash:** source admin credentials from OpenBao ([#3279](https://github.com/paruff/fawkes/issues/3279)) ([3f976ba](https://github.com/paruff/fawkes/commit/3f976ba993b1b6b381bddb4f1e7acaaa1f656a41))
* **verify:** gitops and delivery planes check the staging workload ([#3053](https://github.com/paruff/fawkes/issues/3053)) ([#3162](https://github.com/paruff/fawkes/issues/3162)) ([5fb4a1a](https://github.com/paruff/fawkes/commit/5fb4a1a7596a6a1d625dc6d90b8122f831fa3d82))
* **verify:** security, resources, observability read the staging workload ([#3053](https://github.com/paruff/fawkes/issues/3053)) ([#3163](https://github.com/paruff/fawkes/issues/3163)) ([c1d84b1](https://github.com/paruff/fawkes/commit/c1d84b1f4abbf57b4db3b8dc905dee605319cdf7))


### Docs

* add open questions for the owner on issue 2992 ([#3234](https://github.com/paruff/fawkes/issues/3234)) ([f9d22ea](https://github.com/paruff/fawkes/commit/f9d22eae9a3dd6759c27fea969ce60eb9cc649f6)), closes [#2992](https://github.com/paruff/fawkes/issues/2992)
* **adr:** propose ADR-045, deployment config in the adopter repo ([#3076](https://github.com/paruff/fawkes/issues/3076)) ([#3089](https://github.com/paruff/fawkes/issues/3089)) ([26ad847](https://github.com/paruff/fawkes/commit/26ad847aeab885c0632c0576847a56ca39235b4b))
* **ai-sdlc:** add Goal 2 plans for five Cluster-track items ([#3256](https://github.com/paruff/fawkes/issues/3256)) ([11b6838](https://github.com/paruff/fawkes/commit/11b683802fa3e3af1f79cab6e6ef9ad5de52179f))
* **ai-sdlc:** add Goal 2 plans for five Duet-track items ([#3254](https://github.com/paruff/fawkes/issues/3254)) ([a96a7fa](https://github.com/paruff/fawkes/commit/a96a7fa4534e161753f2687fe8020b787e719e10))
* **ai-sdlc:** add Goal 2 plans for five more Cluster-track items ([#3257](https://github.com/paruff/fawkes/issues/3257)) ([5e80226](https://github.com/paruff/fawkes/commit/5e80226a7be4c06a97added8a7c82974ab739795))
* **ai-sdlc:** add Goal 2 plans for five more Duet-track items ([#3255](https://github.com/paruff/fawkes/issues/3255)) ([a160d25](https://github.com/paruff/fawkes/commit/a160d25832bfb84ed6ce9928277d95cf73e3db20))
* **ai-sdlc:** design note for the nightly canary verification (B0a) ([#3072](https://github.com/paruff/fawkes/issues/3072)) ([a18e49d](https://github.com/paruff/fawkes/commit/a18e49dade0b682475e8d929ec8c7372832c048d))
* **ai-sdlc:** design note for the prod environment and approver ([#3053](https://github.com/paruff/fawkes/issues/3053)) ([#3107](https://github.com/paruff/fawkes/issues/3107)) ([899aacd](https://github.com/paruff/fawkes/commit/899aacd1cd8cad762018805a6efab31c51ad161d))
* **ai-sdlc:** draft release roadmap from 0.4 to control plane ([#3174](https://github.com/paruff/fawkes/issues/3174)) ([eda51c5](https://github.com/paruff/fawkes/commit/eda51c5dc81ae2ce0d5a714678c3ef422277ee21))
* **ai-sdlc:** mark the review-model batches merged ([#3183](https://github.com/paruff/fawkes/issues/3183)) ([#3198](https://github.com/paruff/fawkes/issues/3198)) ([b0b094e](https://github.com/paruff/fawkes/commit/b0b094e63f341a00c30decb188ba0a2af13bcfc4))
* **ai-sdlc:** plan agent and command boundaries in four batches ([#3182](https://github.com/paruff/fawkes/issues/3182)) ([#3187](https://github.com/paruff/fawkes/issues/3187)) ([dd969f7](https://github.com/paruff/fawkes/commit/dd969f7537f56c405509de80440dc2edba8f836d))
* **ai-sdlc:** plan enforcement of the layered review model ([#3183](https://github.com/paruff/fawkes/issues/3183)) ([#3192](https://github.com/paruff/fawkes/issues/3192)) ([04748ce](https://github.com/paruff/fawkes/commit/04748ceffdf3fe0f241448766b03aaf37484a6e2))
* **ai-sdlc:** plan golden-path-verification for every golden path ([#2992](https://github.com/paruff/fawkes/issues/2992)) ([#3205](https://github.com/paruff/fawkes/issues/3205)) ([089be67](https://github.com/paruff/fawkes/commit/089be67e972eae2edd692ba5ea05363662ebf2fb))
* **ai-sdlc:** plan to prove the canary rolls back on a failed smoke test ([#1805](https://github.com/paruff/fawkes/issues/1805)) ([#3170](https://github.com/paruff/fawkes/issues/3170)) ([215a8c0](https://github.com/paruff/fawkes/commit/215a8c0ce62f370efd2189628f6a30bac8dbdcbf))
* **ai-sdlc:** plans for [#3053](https://github.com/paruff/fawkes/issues/3053) cite AC-BETA-01 and 04, not 02 or 03 ([#3165](https://github.com/paruff/fawkes/issues/3165)) ([7f42aa8](https://github.com/paruff/fawkes/commit/7f42aa8daee3b23327c0e7f261bd3ea33c96922a))
* **ai-sdlc:** record the prod environment decisions ([#3053](https://github.com/paruff/fawkes/issues/3053)) ([#3114](https://github.com/paruff/fawkes/issues/3114)) ([1c38f12](https://github.com/paruff/fawkes/commit/1c38f123d61437ce959a88f429b5eda3a0c6122b))
* **ai-sdlc:** track AC-BETA evidence and scope session goals ([#3172](https://github.com/paruff/fawkes/issues/3172)) ([#3173](https://github.com/paruff/fawkes/issues/3173)) ([ce73dc9](https://github.com/paruff/fawkes/commit/ce73dc91fcdf3f822b1f0a9385c454daea144c6d))
* **azure:** plan the module consolidation as small slices ([#3316](https://github.com/paruff/fawkes/issues/3316)) ([a432613](https://github.com/paruff/fawkes/commit/a4326133bad9c5a5672c526612abe8cd7539d1aa))
* **beta:** one epic per milestone, 0.4 [#3228](https://github.com/paruff/fawkes/issues/3228), 0.5 [#3229](https://github.com/paruff/fawkes/issues/3229), 0.6 [#1805](https://github.com/paruff/fawkes/issues/1805) ([#3230](https://github.com/paruff/fawkes/issues/3230)) ([729102d](https://github.com/paruff/fawkes/commit/729102d25125c4ba97ff6127be06be894d8e69bb))
* **devex:** research where the SPACE panel data should come from ([#3274](https://github.com/paruff/fawkes/issues/3274)) ([faecff4](https://github.com/paruff/fawkes/commit/faecff4a06678b83a7fe1b0854ce5be80f5ababa))
* **limitations:** record the scaffold security decisions ([#3282](https://github.com/paruff/fawkes/issues/3282)) ([a05ce0d](https://github.com/paruff/fawkes/commit/a05ce0d2d8d0133a713387bec1eb27864259a1ab)), closes [#2603](https://github.com/paruff/fawkes/issues/2603)
* **review:** add failure modes, risk tiers and round cap to REVIEW ([#3175](https://github.com/paruff/fawkes/issues/3175)) ([0d29bd4](https://github.com/paruff/fawkes/commit/0d29bd4537f469ea30c4bf42fe0aeb4474d655d8))
* **review:** drop style checks and ask for risk and revert ([#3183](https://github.com/paruff/fawkes/issues/3183)) ([#3196](https://github.com/paruff/fawkes/issues/3196)) ([2df891d](https://github.com/paruff/fawkes/commit/2df891d6f8d978a085d76f42bc199890df4ecf57))
* **runbooks:** adopter install on AKS from a tagged release ([#2353](https://github.com/paruff/fawkes/issues/2353)) ([#3048](https://github.com/paruff/fawkes/issues/3048)) ([68567c2](https://github.com/paruff/fawkes/commit/68567c22b06954c8785209821873bb528bb13b32))
* **runbooks:** mark scaffold steps 2 and 3 as automatic ([#3313](https://github.com/paruff/fawkes/issues/3313)) ([0e7e272](https://github.com/paruff/fawkes/commit/0e7e27289b4c596ebec65cccbb864c68f77057fe)), closes [#2599](https://github.com/paruff/fawkes/issues/2599)
* **skills:** spec to measure skill usage against rework ([#2747](https://github.com/paruff/fawkes/issues/2747)) ([#3063](https://github.com/paruff/fawkes/issues/3063)) ([46e66a7](https://github.com/paruff/fawkes/commit/46e66a749d3518067cd4c71776a84b9b9e17d2d7))


### Changed

* **azure:** move the AKS cluster onto the Azure Verified Module ([#3349](https://github.com/paruff/fawkes/issues/3349)) ([0e5be26](https://github.com/paruff/fawkes/commit/0e5be26394673b5602680fd816f2a578a67d5d53))
* **azure:** move the cluster backup and DNS resources into shared modules ([#3318](https://github.com/paruff/fawkes/issues/3318)) ([aea35de](https://github.com/paruff/fawkes/commit/aea35de7de17e836e14309989f29db549aec875f))
* **azure:** take the resource group and network from the shared modules ([#3317](https://github.com/paruff/fawkes/issues/3317)) ([5cda19a](https://github.com/paruff/fawkes/commit/5cda19a38070c88e92ffecdc6abc5ce8bac7772c))


### Chores

* **audit:** delete repo audit files, part 1 of 3 ([#2746](https://github.com/paruff/fawkes/issues/2746)) ([#3084](https://github.com/paruff/fawkes/issues/3084)) ([b145c9e](https://github.com/paruff/fawkes/commit/b145c9e944e7ea98d5ac88c98ace17435eda0876))
* **audit:** delete repo audit files, part 2 of 3 ([#2746](https://github.com/paruff/fawkes/issues/2746)) ([#3085](https://github.com/paruff/fawkes/issues/3085)) ([ba7d0ea](https://github.com/paruff/fawkes/commit/ba7d0eadd8ba827b422b14c3cf73796106cef3a7))
* **audit:** delete repo audit files, part 3 of 3 ([#2746](https://github.com/paruff/fawkes/issues/2746)) ([#3086](https://github.com/paruff/fawkes/issues/3086)) ([1e023dc](https://github.com/paruff/fawkes/commit/1e023dcb9fff8a751a36ab6dde5a76b5354aae1e))
* **dependabot:** ignore Babel 8 majors in design-system ([#3340](https://github.com/paruff/fawkes/issues/3340)) ([93957db](https://github.com/paruff/fawkes/commit/93957db390f43691d08fce43d0057c6314367dd2))
* **deps-dev:** bump @babel/core ([#3344](https://github.com/paruff/fawkes/issues/3344)) ([eadf2bb](https://github.com/paruff/fawkes/commit/eadf2bb9458ef6d11ac460405359ec461aa3c251))
* **deps-dev:** bump @lhci/cli from 0.15.1 to 0.17.0 in /design-system ([#3242](https://github.com/paruff/fawkes/issues/3242)) ([22efa76](https://github.com/paruff/fawkes/commit/22efa76ced528c2fb17ef1058b3e8177baa4bfd4))
* **deps-dev:** bump @rollup/plugin-commonjs in /design-system ([#3243](https://github.com/paruff/fawkes/issues/3243)) ([8b59325](https://github.com/paruff/fawkes/commit/8b593250c3be6e27bb963ac991406aef6c0f2551))
* **deps-dev:** bump @rollup/plugin-terser in /design-system ([#3347](https://github.com/paruff/fawkes/issues/3347)) ([b1e45b4](https://github.com/paruff/fawkes/commit/b1e45b41e3d3857046effb2640c5c98118fa4513))
* **deps-dev:** bump @rollup/plugin-typescript in /design-system ([#3348](https://github.com/paruff/fawkes/issues/3348)) ([ef67ac0](https://github.com/paruff/fawkes/commit/ef67ac08d181b3f2f155c1dd971d3aaa9c4ace2c))
* **deps-dev:** bump @storybook/addon-links from 8.6.18 to 11.0.5 in /design-system ([#3244](https://github.com/paruff/fawkes/issues/3244)) ([e2f176d](https://github.com/paruff/fawkes/commit/e2f176d8335c1747f9f2796143e1bf60681d1934))
* **deps-dev:** bump eslint-plugin-react-hooks in /design-system ([#3327](https://github.com/paruff/fawkes/issues/3327)) ([b85700a](https://github.com/paruff/fawkes/commit/b85700ac60597b5d18de6957243ad025f8610a11))
* **deps-dev:** bump eslint-plugin-storybook in /design-system ([#3324](https://github.com/paruff/fawkes/issues/3324)) ([685e70b](https://github.com/paruff/fawkes/commit/685e70b64738079332a2b4e22ab42eeaa152b3cd))
* **deps-dev:** bump hypothesis from 6.170.32 to 6.172.0 ([#3239](https://github.com/paruff/fawkes/issues/3239)) ([3b88cb7](https://github.com/paruff/fawkes/commit/3b88cb78a08a495d863f42ac425f72176acb9a63))
* **deps-dev:** bump hypothesis from 6.172.0 to 6.173.2 ([#3322](https://github.com/paruff/fawkes/issues/3322)) ([07ef1b1](https://github.com/paruff/fawkes/commit/07ef1b1cfbffe3bfddbce4310c817969afaee447))
* **deps-dev:** bump jest and @types/jest in /design-system ([#3245](https://github.com/paruff/fawkes/issues/3245)) ([d95ed8e](https://github.com/paruff/fawkes/commit/d95ed8e3e2a3295907c87c9e0cdcb587d408d444))
* **deps-dev:** bump jest-axe from 8.0.0 to 11.0.0 in /design-system ([#3336](https://github.com/paruff/fawkes/issues/3336)) ([1d14877](https://github.com/paruff/fawkes/commit/1d14877f452b9adcc5fe46604f7a4b527269ddc4))
* **deps-dev:** bump jest-junit from 16.0.0 to 17.0.0 in /design-system ([#3326](https://github.com/paruff/fawkes/issues/3326)) ([0717400](https://github.com/paruff/fawkes/commit/0717400b0c9f9a193f33436deb72965acc3570e8))
* **deps-dev:** bump markdown-it-py from 4.2.0 to 4.3.0 ([#3095](https://github.com/paruff/fawkes/issues/3095)) ([20aed50](https://github.com/paruff/fawkes/commit/20aed509253c618765c366639cd221481e5e3d48))
* **deps-dev:** bump minimatch in /design-system ([#3269](https://github.com/paruff/fawkes/issues/3269)) ([5d1b34e](https://github.com/paruff/fawkes/commit/5d1b34e2ed53bb2bcd3ac49617616dd6f06cb368))
* **deps-dev:** bump minimatch in /design-system ([#3271](https://github.com/paruff/fawkes/issues/3271)) ([bd53884](https://github.com/paruff/fawkes/commit/bd53884bb2b9558a6e546754cc7472699e10eab0))
* **deps-dev:** bump postcss in /design-system in the npm-patch group ([#3323](https://github.com/paruff/fawkes/issues/3323)) ([a49c3fe](https://github.com/paruff/fawkes/commit/a49c3fefcbe85f1a01c096cc2238974f7f0d73be))
* **deps-dev:** bump pylint from 4.1.5 to 4.2.0 ([#3240](https://github.com/paruff/fawkes/issues/3240)) ([7afc5cb](https://github.com/paruff/fawkes/commit/7afc5cb3e1e6c46a5313fa023999a2f191f449ee))
* **deps-dev:** bump pytest-xdist from 3.8.0 to 3.9.0 ([#3321](https://github.com/paruff/fawkes/issues/3321)) ([ad797cc](https://github.com/paruff/fawkes/commit/ad797cc04fc1ea9400fd41d48bab16dab1fefd89))
* **deps-dev:** bump rollup from 4.62.4 to 4.71.0 in /design-system ([#3345](https://github.com/paruff/fawkes/issues/3345)) ([3e082db](https://github.com/paruff/fawkes/commit/3e082db67dee9a50f877cc4e302437ed8c8f041a))
* **deps-dev:** bump the npm-patch group ([#3241](https://github.com/paruff/fawkes/issues/3241)) ([a2a2f3d](https://github.com/paruff/fawkes/commit/a2a2f3ddd11d48cb446b84069fc2b9d49ebdaebe))
* **deps-dev:** bump the python-patch group with 2 updates ([#3237](https://github.com/paruff/fawkes/issues/3237)) ([5b25ef6](https://github.com/paruff/fawkes/commit/5b25ef6619ecb9148295a3fe3adbde1c45054b39))
* **deps-dev:** bump the python-patch group with 3 updates ([#3094](https://github.com/paruff/fawkes/issues/3094)) ([eda93de](https://github.com/paruff/fawkes/commit/eda93decd3fc3eaf310cb0adf8cedfe9a43f8eae))
* **deps-dev:** bump typescript from 5.9.3 to 7.0.2 in /design-system ([#3335](https://github.com/paruff/fawkes/issues/3335)) ([a9ca80d](https://github.com/paruff/fawkes/commit/a9ca80d3653f51e364153e6bd9661293e24ab915))
* **deps-dev:** bump vite from 6.4.6 to 8.4.2 in /design-system ([#3325](https://github.com/paruff/fawkes/issues/3325)) ([c44f861](https://github.com/paruff/fawkes/commit/c44f861104cadcf39617d47a826107f65d6e7ef2))
* **deps:** bump actions/setup-node from 7.1.0 to 7.2.0 ([#3098](https://github.com/paruff/fawkes/issues/3098)) ([6e1212f](https://github.com/paruff/fawkes/commit/6e1212fe9262dafd6d7d8c2b9803e2f0613b7369))
* **deps:** bump actions/setup-python from 7.0.0 to 7.1.0 ([#3100](https://github.com/paruff/fawkes/issues/3100)) ([4e075a3](https://github.com/paruff/fawkes/commit/4e075a3eb368a2075eed15003d09f6a3ad77e657))
* **deps:** bump anomalyco/opencode/github from 2.4.5 to 2.5.1 ([#3247](https://github.com/paruff/fawkes/issues/3247)) ([0982f7e](https://github.com/paruff/fawkes/commit/0982f7e12d738ef5cbc93ae25ffb5343a1004f65))
* **deps:** bump azure/login from 2.3.1 to 3.1.0 ([#3099](https://github.com/paruff/fawkes/issues/3099)) ([0617b90](https://github.com/paruff/fawkes/commit/0617b90f4da9ec6b4b0b4401ae1a99b4f7e13fd7))
* **deps:** bump brace-expansion from 2.1.4 to 2.1.8 in /design-system ([#3270](https://github.com/paruff/fawkes/issues/3270)) ([30b02de](https://github.com/paruff/fawkes/commit/30b02ded309363bf94645f0ac9dd0490db448285))
* **deps:** bump hashicorp/azurerm in /infra/azure ([#3093](https://github.com/paruff/fawkes/issues/3093)) ([611fc70](https://github.com/paruff/fawkes/commit/611fc70c505a47eba7f2aa25feeeebc078634aaf))
* **deps:** bump the github-actions-patch group with 2 updates ([#3246](https://github.com/paruff/fawkes/issues/3246)) ([7787b8f](https://github.com/paruff/fawkes/commit/7787b8f33ee9d608b1c2262c86fe510b5ceec569))
* **deps:** bump the github-actions-patch group with 3 updates ([#3097](https://github.com/paruff/fawkes/issues/3097)) ([c26d368](https://github.com/paruff/fawkes/commit/c26d36853031fc68250c8f034844b6f3d101e1e5))
* **gitops-templates:** pin gitleaks v8.30.1 like the repo ([#3331](https://github.com/paruff/fawkes/issues/3331)) ([7597ea5](https://github.com/paruff/fawkes/commit/7597ea5ae0c353ad782dfea719961f7a0ab7d9f5))
* **infra:** delete the unused AWS proxy manifest ([#3083](https://github.com/paruff/fawkes/issues/3083)) ([dfb7648](https://github.com/paruff/fawkes/commit/dfb7648cecbe00a536134d717223efdc4c87c82b))
* **infra:** note the Argo CD release must plan as in-place ([#3049](https://github.com/paruff/fawkes/issues/3049)) ([#3102](https://github.com/paruff/fawkes/issues/3102)) ([d2f98a6](https://github.com/paruff/fawkes/commit/d2f98a6513cf07defee2351ed8efab1e2fc8f170))
* **observability:** delete the unused aws, gcp and civo configs ([#3281](https://github.com/paruff/fawkes/issues/3281)) ([61cf8de](https://github.com/paruff/fawkes/commit/61cf8dec7bd95824b2a56fa0d1503b224f50f7d2)), closes [#2377](https://github.com/paruff/fawkes/issues/2377)
* remove the last Jenkins mentions outside docs ([#3300](https://github.com/paruff/fawkes/issues/3300)) ([4f21b1d](https://github.com/paruff/fawkes/commit/4f21b1d7b09999e9f0d8701ecd4debfd45cb3737))
* **samples:** delete the sample apps and their deferred Argo apps ([#3090](https://github.com/paruff/fawkes/issues/3090)) ([0b6bb24](https://github.com/paruff/fawkes/commit/0b6bb247497104a7c1ff210b67472b0cb345c189))
* **smart-alerting:** update image tag to 0680482 ([#3355](https://github.com/paruff/fawkes/issues/3355)) ([8340959](https://github.com/paruff/fawkes/commit/8340959fe99b3ffc54bdcd807a850345419f26cd))
* **smart-alerting:** update image tag to 31df307 ([#3315](https://github.com/paruff/fawkes/issues/3315)) ([7d2eb7f](https://github.com/paruff/fawkes/commit/7d2eb7f69733144bac45690fb1f7eebfc103fcbe))
* **smart-alerting:** update image tag to 4ef2f69 ([#3354](https://github.com/paruff/fawkes/issues/3354)) ([0680482](https://github.com/paruff/fawkes/commit/068048274fe91241640e947f35f7dbbbaeb4b8cb))
* **smart-alerting:** update image tag to 5813019 ([#3362](https://github.com/paruff/fawkes/issues/3362)) ([6d327a8](https://github.com/paruff/fawkes/commit/6d327a86e28b61efa580979a6604a7dd40c48c2b))
* **smart-alerting:** update image tag to 8340959 ([#3358](https://github.com/paruff/fawkes/issues/3358)) ([a526657](https://github.com/paruff/fawkes/commit/a5266577cdefc71816c143452a6880d6cb976f8b))
* **smart-alerting:** update image tag to 9c9b852 ([#3312](https://github.com/paruff/fawkes/issues/3312)) ([e822808](https://github.com/paruff/fawkes/commit/e822808f181c4ecbe6a0ea8d03f5ee3a2254a48c))
* **smart-alerting:** update image tag to a526657 ([#3361](https://github.com/paruff/fawkes/issues/3361)) ([5813019](https://github.com/paruff/fawkes/commit/58130198d8e0d8c25f430540feb68d21e17eacb2))
* **smart-alerting:** update image tag to b1e9438 ([#3351](https://github.com/paruff/fawkes/issues/3351)) ([4ef2f69](https://github.com/paruff/fawkes/commit/4ef2f69f9110d541a04872efeb3cf4feb0a8e893))
* **smart-alerting:** update image tag to e822808 ([#3314](https://github.com/paruff/fawkes/issues/3314)) ([31df307](https://github.com/paruff/fawkes/commit/31df307f571a4b080bdf902ccbae7b72e2f27e6a))
* **smart-alerting:** update image tag to edc2c34 ([#3341](https://github.com/paruff/fawkes/issues/3341)) ([b1e9438](https://github.com/paruff/fawkes/commit/b1e943892b9db0a31f9fc8ebb28e05f052fe650d))
* **space-metrics:** update image tag to 521db47 ([#3294](https://github.com/paruff/fawkes/issues/3294)) ([8192bf6](https://github.com/paruff/fawkes/commit/8192bf6c8701ee783cc347d57ac2f49d571da566))
* **space-metrics:** update image tag to 710a9f6 ([#3148](https://github.com/paruff/fawkes/issues/3148)) ([b94115b](https://github.com/paruff/fawkes/commit/b94115b9553bde76ba935fa60bc743ea491b65c4))
* **space-metrics:** update image tag to edc2c34 ([#3342](https://github.com/paruff/fawkes/issues/3342)) ([29248b7](https://github.com/paruff/fawkes/commit/29248b728927d33fabb36731d871e89cfdd46029))
* **tekton:** Paketo builder 0.0.250 ([#3220](https://github.com/paruff/fawkes/issues/3220)) ([#3288](https://github.com/paruff/fawkes/issues/3288)) ([a82414c](https://github.com/paruff/fawkes/commit/a82414c51abb67347c27367d2f435c0ad0b06837))
* **templates:** build scaffolded services with Buildpacks, drop kaniko ([#3220](https://github.com/paruff/fawkes/issues/3220)) ([#3284](https://github.com/paruff/fawkes/issues/3284)) ([fcfec6d](https://github.com/paruff/fawkes/commit/fcfec6df0a33297efd5a66ecb8ba270cfb80bb2f))

## [0.3.167](https://github.com/paruff/fawkes/compare/v0.3.166...v0.3.167) (2026-12-12)


### Added

* **design-system:** primary button to Flame with a Night label (D14) ([#3020](https://github.com/paruff/fawkes/issues/3020)) ([8867466](https://github.com/paruff/fawkes/commit/8867466ef7a08e9fdbdb9fc9b6c2ea45dfe10ea1))
* **golden-paths:** onboard beta-check-fawkes-path ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2973](https://github.com/paruff/fawkes/issues/2973)) ([8e90d3f](https://github.com/paruff/fawkes/commit/8e90d3f7705459832af39ae04f2dcd74acc2cfa4))
* **grafana:** serve Grafana over HTTPS behind GitHub sign-in ([#2190](https://github.com/paruff/fawkes/issues/2190)) ([#3027](https://github.com/paruff/fawkes/issues/3027)) ([d2ffe15](https://github.com/paruff/fawkes/commit/d2ffe15edc7e28985eb8a484512641e077ba62e7))
* **grafana:** sign in with GitHub, limited to the uFawkes org ([#2190](https://github.com/paruff/fawkes/issues/2190)) ([#3026](https://github.com/paruff/fawkes/issues/3026)) ([a11680d](https://github.com/paruff/fawkes/commit/a11680d8ebd0c50183df36c69f37a66d5bd0afbf))
* **infra:** add the AKS Argo CD root with SSO values ([#2190](https://github.com/paruff/fawkes/issues/2190)) ([#2982](https://github.com/paruff/fawkes/issues/2982)) ([00b3074](https://github.com/paruff/fawkes/commit/00b3074bdd58d4128e900634cf7f0679e5cb3459))
* **infra:** let the argocd module take per-environment values ([#2190](https://github.com/paruff/fawkes/issues/2190)) ([#2975](https://github.com/paruff/fawkes/issues/2975)) ([ad85142](https://github.com/paruff/fawkes/commit/ad851423d5c7d1ceb266785cf8e5835980015048))
* **platform:** GitHub OAuth secrets for Grafana and Backstage ([#2190](https://github.com/paruff/fawkes/issues/2190)) ([#3025](https://github.com/paruff/fawkes/issues/3025)) ([29b1b76](https://github.com/paruff/fawkes/commit/29b1b760ab78eccdc49282dc6497f96f80044720))
* **platform:** one revision parameter pins what the ApplicationSets deploy ([#2353](https://github.com/paruff/fawkes/issues/2353)) ([#3039](https://github.com/paruff/fawkes/issues/3039)) ([23c848d](https://github.com/paruff/fawkes/commit/23c848d018e06bb2c2bda38608f3bbab6541e51f))
* **scripts:** name missing onboarding grants before the first run ([#2998](https://github.com/paruff/fawkes/issues/2998)) ([7068cd0](https://github.com/paruff/fawkes/commit/7068cd0d76eae3160ed4035dfd5834635af85759))
* **space-metrics:** require a bearer token on the write routes ([#2961](https://github.com/paruff/fawkes/issues/2961)) ([70dcb58](https://github.com/paruff/fawkes/commit/70dcb58add57372f8a072306f78606d1b5af28bf))


### Fixed

* **anomaly-detection:** import models from where the image puts them ([#2939](https://github.com/paruff/fawkes/issues/2939)) ([28feeab](https://github.com/paruff/fawkes/commit/28feeabc4cb7707c644a99092c5ed07141f79fce))
* **anomaly-detection:** require a second method to confirm a forest hit ([#2940](https://github.com/paruff/fawkes/issues/2940)) ([7da32cd](https://github.com/paruff/fawkes/commit/7da32cd8c3fb7899b8318d113792ced0c839c836))
* **bots:** remove the unused direct submit routes ([#2959](https://github.com/paruff/fawkes/issues/2959)) ([3b84d01](https://github.com/paruff/fawkes/commit/3b84d010614c48cb5cf889dfb14c654f308093d2))
* **ci:** fail coverage script when service tests fail ([#2933](https://github.com/paruff/fawkes/issues/2933)) ([ee669ce](https://github.com/paruff/fawkes/commit/ee669ce2a0237843a179b5465057854e1c3d21df))
* **ci:** pin terraform-apply download-artifact to a real v8 commit ([#2971](https://github.com/paruff/fawkes/issues/2971)) ([272004e](https://github.com/paruff/fawkes/commit/272004ee4402fc625bd595957cb2fac50e389dcd))
* **ci:** plan on push, apply only changed roots, alert on failed apply ([#2974](https://github.com/paruff/fawkes/issues/2974)) ([2e820bc](https://github.com/paruff/fawkes/commit/2e820bc441b0b5e9431dcf5ab5c43bf3de486760))
* **ci:** set the git identity where the docs deploy commits ([#2956](https://github.com/paruff/fawkes/issues/2956)) ([2ec67ae](https://github.com/paruff/fawkes/commit/2ec67ae845ed298ba6b41883933af60e56eaf601))
* **design-system:** give the loading spinner a status role ([#2938](https://github.com/paruff/fawkes/issues/2938)) ([8899e0e](https://github.com/paruff/fawkes/commit/8899e0e0fc26534fa2291cfc7c49dc4d4d239e76))
* **devex-survey:** lock the recipient and require a body on submit ([#2945](https://github.com/paruff/fawkes/issues/2945)) ([706881b](https://github.com/paruff/fawkes/commit/706881bfc8d20292fd3c5f0c9f6c28e1c678719f))
* **devex-survey:** read NASA-TLX analytics from the assessments ([#2947](https://github.com/paruff/fawkes/issues/2947)) ([a8a5d2c](https://github.com/paruff/fawkes/commit/a8a5d2c7258962ebe73128dc456dbbfb247e912c))
* **experimentation:** answer 422 when variant allocations do not sum to 1 ([#2941](https://github.com/paruff/fawkes/issues/2941)) ([a85bb35](https://github.com/paruff/fawkes/commit/a85bb351fc16a3fe4c49e6228429924b5c5356ee))
* **experimentation:** reject a zero traffic share whatever the hash ([#2994](https://github.com/paruff/fawkes/issues/2994)) ([2de2991](https://github.com/paruff/fawkes/commit/2de2991f6a2f3b7ac4d0554a08a1b6bc908d2239))
* **feedback-bot:** answer 503 until a slash command token is set ([#2957](https://github.com/paruff/fawkes/issues/2957)) ([ce805a1](https://github.com/paruff/fawkes/commit/ce805a100ac4db96b89ffc15cf8800225194f6d2))
* **feedback:** keep min_rating as a lower bound and skip screenshots ([#2935](https://github.com/paruff/fawkes/issues/2935)) ([30dc17b](https://github.com/paruff/fawkes/commit/30dc17bace3cfd29eca47f076dcc73b854e6b89e))
* **friction-bot:** answer 503 until a Mattermost token is set ([#2958](https://github.com/paruff/fawkes/issues/2958)) ([a56db75](https://github.com/paruff/fawkes/commit/a56db751d5e6a5b05e4c07487edbf3aec631e16b))
* **friction-bot:** answer 503 until a Slack signing secret is set ([#2960](https://github.com/paruff/fawkes/issues/2960)) ([cfeb72f](https://github.com/paruff/fawkes/commit/cfeb72f5be2aaa96cb247d1876cc0fd2f04153f7))
* **gitops-plane:** count only the Rollout's pods as service pods ([#2967](https://github.com/paruff/fawkes/issues/2967)) ([9b93e78](https://github.com/paruff/fawkes/commit/9b93e7874636222a00be4a95b20142b0806dca4c))
* **insights,vsm:** run session-using routes off the event loop ([#2997](https://github.com/paruff/fawkes/issues/2997)) ([09502c3](https://github.com/paruff/fawkes/commit/09502c383d0dd3522a5ffd7484d71c5797c38c7b))
* **nps:** claim the survey link before inserting a response ([#2936](https://github.com/paruff/fawkes/issues/2936)) ([5ee62e6](https://github.com/paruff/fawkes/commit/5ee62e6d2c508c8008a710ac5936a4c7daf9733d))
* **nps:** pin the image to the published digest-tag ([#3009](https://github.com/paruff/fawkes/issues/3009)) ([1dd1048](https://github.com/paruff/fawkes/commit/1dd104819dab3a0b5cf57f533816b346829401ff))
* **observability:** stop scraping Backstage, which has no metrics ([#3000](https://github.com/paruff/fawkes/issues/3000)) ([b4f29f6](https://github.com/paruff/fawkes/commit/b4f29f60e4c876caf1ced9a190043a955af52b89))
* **otel:** keep the memory limiter under the collector's container limit ([#2944](https://github.com/paruff/fawkes/issues/2944)) ([09ad245](https://github.com/paruff/fawkes/commit/09ad24548726e43abec62090981bbc2ee480f5f4))
* **platform:** pin both spellings of the Fawkes repo URL ([#2353](https://github.com/paruff/fawkes/issues/2353)) ([#3040](https://github.com/paruff/fawkes/issues/3040)) ([afaea90](https://github.com/paruff/fawkes/commit/afaea902d0cf85a59f6601e3177a6706154a3254))
* **score:** substitute ${ENVIRONMENT} across the whole SCORE file ([#2937](https://github.com/paruff/fawkes/issues/2937)) ([fc2ed2f](https://github.com/paruff/fawkes/commit/fc2ed2fde8a3b0535efc285c9902fa1093912a13))
* **scripts:** post the block reason as a comment before moving the card ([#2996](https://github.com/paruff/fawkes/issues/2996)) ([1e0044c](https://github.com/paruff/fawkes/commit/1e0044c28077da5dbddf5fe920d24f152a8946c2))
* **scripts:** pr-ready sets status and gate in two calls ([#3019](https://github.com/paruff/fawkes/issues/3019)) ([683587b](https://github.com/paruff/fawkes/commit/683587b568098afb579764cf4f857884897dde52)), closes [#2521](https://github.com/paruff/fawkes/issues/2521)
* **secrets:** let the argocd namespace use the openbao store ([#2190](https://github.com/paruff/fawkes/issues/2190)) ([#2987](https://github.com/paruff/fawkes/issues/2987)) ([1d6d489](https://github.com/paruff/fawkes/commit/1d6d489866add86c42a49053878b3185b6e019f2))
* **services:** make database health checks report and log the real state ([#2943](https://github.com/paruff/fawkes/issues/2943)) ([d84dc38](https://github.com/paruff/fawkes/commit/d84dc38a4e92cdebba0dd2517cd2b7d86e73b6f2))
* **services:** pin ai-code-review and anomaly-detection images ([#3010](https://github.com/paruff/fawkes/issues/3010)) ([e65d0b3](https://github.com/paruff/fawkes/commit/e65d0b3bdb922a69b4e6c3422e8f9410cab9b534))
* **skills:** apply the lint allowlist ratchet to staged files only ([#2995](https://github.com/paruff/fawkes/issues/2995)) ([3ffd4bc](https://github.com/paruff/fawkes/commit/3ffd4bc3102312cecd2f4230bb6a539508381975))
* **space-metrics:** cap the health score at 100 ([#2934](https://github.com/paruff/fawkes/issues/2934)) ([2f6ff9e](https://github.com/paruff/fawkes/commit/2f6ff9eda67aa98df7ba4fb6e9a2e25d9fca0475))
* **tekton:** stop reusing cached OS-package layers in golden path ([#2966](https://github.com/paruff/fawkes/issues/2966)) ([61159fd](https://github.com/paruff/fawkes/commit/61159fdb200212ade9b6deb786f133d8612207d5))
* **template:** pin the golden-path example images ([#3011](https://github.com/paruff/fawkes/issues/3011)) ([65ff661](https://github.com/paruff/fawkes/commit/65ff6616bcf2fb03aaf3c7db50880cc1748019f3))
* **templates:** stop reusing cached OS-package layers in skeletons ([#2968](https://github.com/paruff/fawkes/issues/2968)) ([8cb4e7f](https://github.com/paruff/fawkes/commit/8cb4e7f79b6c94621bbc6f73b77c864389289aa7))
* **vsm,insights:** store naive UTC in every DateTime column ([#2948](https://github.com/paruff/fawkes/issues/2948)) ([2128e8e](https://github.com/paruff/fawkes/commit/2128e8e95555e7d09cd76130aebb8858364edd15))
* **vsm:** answer 501 from the Focalboard sync routes ([#2950](https://github.com/paruff/fawkes/issues/2950)) ([0279d57](https://github.com/paruff/fawkes/commit/0279d57e3f7e44a6909b6a6507335185a6606d92))


### Docs

* **adr:** accept ADR-044, drop the chart that does not exist ([#2353](https://github.com/paruff/fawkes/issues/2353)) ([#3038](https://github.com/paruff/fawkes/issues/3038)) ([e280572](https://github.com/paruff/fawkes/commit/e280572d8389650626a0d7552717e165c56422c9))
* **adr:** propose ADR-043 SSO with GitHub identities ([#2190](https://github.com/paruff/fawkes/issues/2190)) ([#2969](https://github.com/paruff/fawkes/issues/2969)) ([13cda47](https://github.com/paruff/fawkes/commit/13cda47f9382ee2c8297239795c34414151904c0))
* **adr:** propose ADR-044 what a Fawkes release contains ([#2353](https://github.com/paruff/fawkes/issues/2353)) ([#2970](https://github.com/paruff/fawkes/issues/2970)) ([c30d793](https://github.com/paruff/fawkes/commit/c30d7931cfbf875c2131669ddddb7c554abf5029))
* **ai-sdlc:** approve spec and add plan for [#1806](https://github.com/paruff/fawkes/issues/1806) ([#3037](https://github.com/paruff/fawkes/issues/3037)) ([43e81c0](https://github.com/paruff/fawkes/commit/43e81c074a50f7ccef5f678b4810319b0679d716))
* **ai-sdlc:** provisional spec for production-grade delivery ([#1806](https://github.com/paruff/fawkes/issues/1806)) ([#3028](https://github.com/paruff/fawkes/issues/3028)) ([de64278](https://github.com/paruff/fawkes/commit/de64278c310225f05efcf5b45573b3149509e87d))
* **beta:** record the owner's language and UI access decisions ([#2993](https://github.com/paruff/fawkes/issues/2993)) ([49e871a](https://github.com/paruff/fawkes/commit/49e871a81dcb6dcacb91ab31d9bfa28ef3b67e68))
* **gateway:** plan the ingress-nginx policy changes ([#3018](https://github.com/paruff/fawkes/issues/3018)) ([231d4dc](https://github.com/paruff/fawkes/commit/231d4dcc826b2dfbb8cb910f1c6f2baeb5d68fc6))
* glossary and how-tos drop the Jenkins tool rows ([#3006](https://github.com/paruff/fawkes/issues/3006)) ([b16ce3f](https://github.com/paruff/fawkes/commit/b16ce3f3dd546e18885939fb71fe85ca0227a9c8))
* **infra:** note that CI applies the AKS Argo CD root ([#2190](https://github.com/paruff/fawkes/issues/2190)) ([#2984](https://github.com/paruff/fawkes/issues/2984)) ([2af9dd7](https://github.com/paruff/fawkes/commit/2af9dd720d13b4417758a65624e9faf54b3420eb))
* **infra:** say where the AKS Argo CD root is applied ([#2190](https://github.com/paruff/fawkes/issues/2190)) ([#2986](https://github.com/paruff/fawkes/issues/2986)) ([d259976](https://github.com/paruff/fawkes/commit/d25997674edb8ad728d7e926a09cfcd787f6dde3))
* last doc pages stop describing Jenkins ([#3007](https://github.com/paruff/fawkes/issues/3007)) ([0b0cd43](https://github.com/paruff/fawkes/commit/0b0cd43cb30697f677dffe45bfcc6b911e2ffd86))
* nav and quick-start stop describing Jenkins ([#3003](https://github.com/paruff/fawkes/issues/3003)) ([c3453aa](https://github.com/paruff/fawkes/commit/c3453aa67010d96b1d401c34c78b98b07f9a45fa))
* **observability:** drop Fluent Bit from the current docs ([#3014](https://github.com/paruff/fawkes/issues/3014)) ([c2b1149](https://github.com/paruff/fawkes/commit/c2b114906cde4e1c5067186503b817091556b588))
* point the remaining hints at make dev-up ([#3015](https://github.com/paruff/fawkes/issues/3015)) ([8c493b6](https://github.com/paruff/fawkes/commit/8c493b639ca64509c39f8337ae0139244371a977))
* **postgresql:** back up before the one-way 17 to 18 upgrade ([#3012](https://github.com/paruff/fawkes/issues/3012)) ([fa95d56](https://github.com/paruff/fawkes/commit/fa95d566aa3f8f0ae8f7bb3ce1d4ed5449d25cfe))
* **readme:** drop the AWS Activate and partnership claims ([#3001](https://github.com/paruff/fawkes/issues/3001)) ([fbe786b](https://github.com/paruff/fawkes/commit/fbe786b82539c62674dc97bb357b664d59946713))
* runbooks and demo guides stop describing Jenkins ([#3005](https://github.com/paruff/fawkes/issues/3005)) ([11c44cc](https://github.com/paruff/fawkes/commit/11c44cc01a88104208cb70693ed9a9479835e5db))
* **security:** show the Tekton quality gates, not a Jenkinsfile ([#3002](https://github.com/paruff/fawkes/issues/3002)) ([1d2cdb7](https://github.com/paruff/fawkes/commit/1d2cdb7b329e944bdf16a7400e9262262382df1b))
* test strategy and sizing stop describing Jenkins ([#3004](https://github.com/paruff/fawkes/issues/3004)) ([e2d1c05](https://github.com/paruff/fawkes/commit/e2d1c05501ede5361665a5b4847f0d3296a3f59c))
* **versions:** Weaviate current, DataHub deferred in the inventory ([#3008](https://github.com/paruff/fawkes/issues/3008)) ([fb42ac2](https://github.com/paruff/fawkes/commit/fb42ac24bf51bfc558b421d778f8cebc29f4d948)), closes [#2392](https://github.com/paruff/fawkes/issues/2392)


### Changed

* **types:** clear devex-survey-automation from the baseline ([#2227](https://github.com/paruff/fawkes/issues/2227)) ([#3022](https://github.com/paruff/fawkes/issues/3022)) ([db198b6](https://github.com/paruff/fawkes/commit/db198b634ef44d7db8f687ae6ded9d415e4bac3b))
* **types:** clear space-metrics from the mypy baseline ([#2227](https://github.com/paruff/fawkes/issues/2227)) ([#3021](https://github.com/paruff/fawkes/issues/3021)) ([30e1ea3](https://github.com/paruff/fawkes/commit/30e1ea32cecd215d74cd7360658ab320be692558))
* **types:** clear the mypy baseline and delete it ([#2227](https://github.com/paruff/fawkes/issues/2227)) ([#3023](https://github.com/paruff/fawkes/issues/3023)) ([7e027b4](https://github.com/paruff/fawkes/commit/7e027b43c10cd8351c5730dd6ceaffa40a17271a))


### Chores

* delete the unversioned deploy-local script ([#3016](https://github.com/paruff/fawkes/issues/3016)) ([96352d7](https://github.com/paruff/fawkes/commit/96352d7347818a7a2109874d2fc67c3c50d30414))
* **dora-metrics:** update image tag to 22de6de ([#2820](https://github.com/paruff/fawkes/issues/2820)) ([720ae1f](https://github.com/paruff/fawkes/commit/720ae1faae646e2850102861130dca7890454e4b))
* **space-metrics:** pin image 70dcb58a ([#2962](https://github.com/paruff/fawkes/issues/2962)) ([84425b2](https://github.com/paruff/fawkes/commit/84425b2830d13dac1bdc0462c5c1d50065097fe4))

## [0.3.166](https://github.com/paruff/fawkes/compare/v0.3.165...v0.3.166) (2026-12-06)


### Added

* **azure:** Dadsv6 node pools and an opt-in Spot pool ([#2506](https://github.com/paruff/fawkes/issues/2506)) ([3a89438](https://github.com/paruff/fawkes/commit/3a8943827d66d540eac4347099537aef17ae3454))
* **backstage:** devportal verification plane ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2579](https://github.com/paruff/fawkes/issues/2579)) ([1be19e6](https://github.com/paruff/fawkes/commit/1be19e61b2d8ca261c98ef70922342159698c670))
* **backstage:** register the reference services in the catalog ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2573](https://github.com/paruff/fawkes/issues/2573)) ([67fed32](https://github.com/paruff/fawkes/commit/67fed325d9ce3ae100af7af28376c0f16fae23ce))
* **backstage:** scaffolder-only service token ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2580](https://github.com/paruff/fawkes/issues/2580)) ([5137e9d](https://github.com/paruff/fawkes/commit/5137e9d4af8800881a3a2cb17b776a8ca7460aec))
* **ci:** verification runs on a NAS self-hosted runner ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2555](https://github.com/paruff/fawkes/issues/2555)) ([c294660](https://github.com/paruff/fawkes/commit/c2946602ba3738cdc48f48927403beb57c0c0253))
* **external-dns:** upgrade to 1.24.0; remove DevLake references ([#2391](https://github.com/paruff/fawkes/issues/2391)) ([#2612](https://github.com/paruff/fawkes/issues/2612)) ([7f6565c](https://github.com/paruff/fawkes/commit/7f6565c316ce2c218d9e4811ca9d6ff2e3ef4ff6))
* **golden-paths:** add java-fawkes-path to the golden-paths set ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2563](https://github.com/paruff/fawkes/issues/2563)) ([a34ddb0](https://github.com/paruff/fawkes/commit/a34ddb0b58e9f4dc19a84d2be0fc83200bc0466d))
* **golden-paths:** onboard scaffold-check-fawkes-path ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2589](https://github.com/paruff/fawkes/issues/2589)) ([1bbcaec](https://github.com/paruff/fawkes/commit/1bbcaec3065ec6b3e09e3a0ff406db1af1282e14))
* **hooks:** add hooks-doctor, bypass check, escape-rate metric ([#2730](https://github.com/paruff/fawkes/issues/2730)) ([#2761](https://github.com/paruff/fawkes/issues/2761)) ([05b8126](https://github.com/paruff/fawkes/commit/05b8126f34e81328507cab695626494e4e503db8))
* **hooks:** add pre-push PR size gate ([#2729](https://github.com/paruff/fawkes/issues/2729)) ([#2759](https://github.com/paruff/fawkes/issues/2759)) ([83f78ee](https://github.com/paruff/fawkes/commit/83f78ee571d6dcf4b6b8e5ca5a949cf4725e45a0))
* **hooks:** deny --no-verify and other hook bypasses ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2605](https://github.com/paruff/fawkes/issues/2605)) ([4fdd784](https://github.com/paruff/fawkes/commit/4fdd784e570e0788e93967a698860c1d139c9315))
* **mcp:** add opsmate-docker MCP server ([#2687](https://github.com/paruff/fawkes/issues/2687)) ([3f02c46](https://github.com/paruff/fawkes/commit/3f02c46f7a9b507f1eb6518e05c365412486d652))
* **mcp:** add opsmate-kubernetes-lan for the k3s-lan cluster ([#2774](https://github.com/paruff/fawkes/issues/2774)) ([5ddecd4](https://github.com/paruff/fawkes/commit/5ddecd4562190eef8ba6c98ebb49e1de45d1d105))
* **mcp:** add opsmate-prometheus-lan for the k3s-lan cluster ([#2775](https://github.com/paruff/fawkes/issues/2775)) ([cf9e7fc](https://github.com/paruff/fawkes/commit/cf9e7fc87b2b05d158b644681f2d99d7d7144978))
* **mcp:** start the Prometheus port-forward in the opsmate wrapper ([#2768](https://github.com/paruff/fawkes/issues/2768)) ([f81be0d](https://github.com/paruff/fawkes/commit/f81be0d139f708b6ab2724accae7481ac7178e31))
* **observability:** upgrade kube-prometheus-stack to 93.11.1 ([#2514](https://github.com/paruff/fawkes/issues/2514)) ([587e484](https://github.com/paruff/fawkes/commit/587e4849a4309230bb89e1a6515afebbf8ed42f2))
* **openbao:** deploy OpenBao with a static seal and self-init ([#2525](https://github.com/paruff/fawkes/issues/2525)) ([901a49c](https://github.com/paruff/fawkes/commit/901a49cca14dc5898cbcb3d19d4ef00706fd0d73))
* **openbao:** secrets live in OpenBao; Vault deleted ([#2527](https://github.com/paruff/fawkes/issues/2527)) ([2e166d4](https://github.com/paruff/fawkes/commit/2e166d4f191b9660dd014546a71ede2552f5b46e))
* **opencode:** add 10 skills and 9 commands for IDP platform ([#2594](https://github.com/paruff/fawkes/issues/2594)) ([d2525b2](https://github.com/paruff/fawkes/commit/d2525b2af03c83bd2b0c9d8b9e6d63e3ba2f40d8))
* **opencode:** platform integration - MCP servers, 10 skills, 9 commands, 4 agents ([#2578](https://github.com/paruff/fawkes/issues/2578)) ([8485c9b](https://github.com/paruff/fawkes/commit/8485c9bc92dae98aff6ed6f8d3df2a026ee7d882))
* **opencode:** restore serena and add unified observability MCP ([#2607](https://github.com/paruff/fawkes/issues/2607)) ([ed3349f](https://github.com/paruff/fawkes/commit/ed3349f2a5ad6efd6508cde6b126d0a3d8404190))
* **platform:** golden-paths ApplicationSet and AppProject, Python only ([#2543](https://github.com/paruff/fawkes/issues/2543)) ([a8473ac](https://github.com/paruff/fawkes/commit/a8473ac538e59cde83b4a659e095d0d52dc15e5d))
* **scripts:** session.sh verifies repo, Azure and LAN at start and stop ([#2550](https://github.com/paruff/fawkes/issues/2550)) ([d3d3fa7](https://github.com/paruff/fawkes/commit/d3d3fa73f37c0258ec8c0cf2bd893c91a7cb9ca3))
* **scripts:** watch-pipelinerun.sh waits on a PipelineRun ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2593](https://github.com/paruff/fawkes/issues/2593)) ([1776670](https://github.com/paruff/fawkes/commit/1776670904706857409064f0e818e33f40266e3d))
* **skills:** add LLM routing eval harness ([#2737](https://github.com/paruff/fawkes/issues/2737)) ([bc42753](https://github.com/paruff/fawkes/commit/bc42753479bff3bdaf1ac01b70fe4073928c7303))
* **skills:** add skill lint pipeline, allowlist, creator, and template ([#2696](https://github.com/paruff/fawkes/issues/2696)) ([f10e879](https://github.com/paruff/fawkes/commit/f10e879fa6fcac2164e0b8c182a0c4ccc3413da5))
* **skills:** check skill-router data in CI ([#2734](https://github.com/paruff/fawkes/issues/2734)) ([eeb4c5f](https://github.com/paruff/fawkes/commit/eeb4c5f698a4d429edc2e79464aeb2e1e721aafd))
* **skills:** graduate adr-writer, delivery, dora-instrumentor, pre-commit-local ([#2739](https://github.com/paruff/fawkes/issues/2739)) ([699f752](https://github.com/paruff/fawkes/commit/699f75217d6b1461b0febf7265df61ba1a2be1db))
* **skills:** graduate four skills to the full schema ([#2735](https://github.com/paruff/fawkes/issues/2735)) ([23f0c19](https://github.com/paruff/fawkes/commit/23f0c199743499526d4f81479da0c213d429f6e2))
* **skills:** graduate lang-go, lang-python, opentelemetry, observability ([#2749](https://github.com/paruff/fawkes/issues/2749)) ([8948571](https://github.com/paruff/fawkes/commit/8948571d4950de31605f1dbc567fe8a6d6decb10))
* **skills:** graduate three rule-card skills (batch 2) ([#2736](https://github.com/paruff/fawkes/issues/2736)) ([7094869](https://github.com/paruff/fawkes/commit/709486901bff58e817b846bbd929f390f7cf9198))
* **smart-alerting:** deploy it with its own Valkey and an OpenBao token ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2574](https://github.com/paruff/fawkes/issues/2574)) ([84cc910](https://github.com/paruff/fawkes/commit/84cc910d5da71cad60d9c886b3b249f885c8dd1c))
* **tekton:** a push to java-fawkes-path starts the shared pipeline ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2564](https://github.com/paruff/fawkes/issues/2564)) ([36542ad](https://github.com/paruff/fawkes/commit/36542ad54c36f6a551822e9800c83d03ba05fdd7))
* **tekton:** one golden-path pipeline, selected by a language parameter ([#2561](https://github.com/paruff/fawkes/issues/2561)) ([962e42a](https://github.com/paruff/fawkes/commit/962e42abe25c564e25db543541ca1e13f4634bb0))
* **tekton:** scan the source for committed credentials before building ([#2666](https://github.com/paruff/fawkes/issues/2666)) ([1cd8101](https://github.com/paruff/fawkes/commit/1cd8101e55bf763d2770260624e6140ac944fb46))
* **tekton:** sign images and attach an SBOM ([#2503](https://github.com/paruff/fawkes/issues/2503)) ([03c14fc](https://github.com/paruff/fawkes/commit/03c14fc1fcdafc3ffca639e10ddb7897da3f13bc))
* **tekton:** trigger for any &lt;name&gt;-fawkes-path repo ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2588](https://github.com/paruff/fawkes/issues/2588)) ([a2f9928](https://github.com/paruff/fawkes/commit/a2f99280713b4f665ba48fd249047a912d8af1ec))
* **templates:** python-service creates the pipeline webhook ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2587](https://github.com/paruff/fawkes/issues/2587)) ([de776ac](https://github.com/paruff/fawkes/commit/de776ac92204c442bb49ad3f49dba73f8c919925))
* **templates:** python-service scaffolds what python-fawkes-path runs ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2552](https://github.com/paruff/fawkes/issues/2552)) ([eb29417](https://github.com/paruff/fawkes/commit/eb29417a282853ef58a51b96f984692963347819))
* **test:** add test-infra, test-live, test-coverage and per-service coverage table ([#2659](https://github.com/paruff/fawkes/issues/2659)) ([e695c60](https://github.com/paruff/fawkes/commit/e695c6094846d628cdac4577315638833207c0b4))
* **test:** add test-live-lan, the LAN k3s release gate ([#2724](https://github.com/paruff/fawkes/issues/2724)) ([#2769](https://github.com/paruff/fawkes/issues/2769)) ([daaf392](https://github.com/paruff/fawkes/commit/daaf3923122c8753ce07d26285d4913fb5dbf9b1))


### Fixed

* **backstage:** delete divergent values.yaml ([#2726](https://github.com/paruff/fawkes/issues/2726)) ([#2765](https://github.com/paruff/fawkes/issues/2765)) ([aa31d5d](https://github.com/paruff/fawkes/commit/aa31d5d52fa62a86b69b57b94e9c6a4dd2dd0b29))
* **backstage:** GitHub integration and token for publish:github ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2586](https://github.com/paruff/fawkes/issues/2586)) ([6a1785a](https://github.com/paruff/fawkes/commit/6a1785a85e56d46cd5bf1ec29d5acc4f54813c74))
* **backstage:** give the devex plane a catalog-read token ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2566](https://github.com/paruff/fawkes/issues/2566)) ([97b9ba8](https://github.com/paruff/fawkes/commit/97b9ba8497deacc959f1ca0399564798bb6f70cd))
* **backstage:** load the image default config with the token config ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2570](https://github.com/paruff/fawkes/issues/2570)) ([edebd7b](https://github.com/paruff/fawkes/commit/edebd7bddf6b657d5aa81291dbd13cec8a617569))
* **backstage:** move ignored Helm values under backstage: ([#2726](https://github.com/paruff/fawkes/issues/2726)) ([#2764](https://github.com/paruff/fawkes/issues/2764)) ([44dbace](https://github.com/paruff/fawkes/commit/44dbace8a85ef6a29ed40fe959fbaf08e9c17e3f))
* **backstage:** register the golden-path templates ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2581](https://github.com/paruff/fawkes/issues/2581)) ([df82575](https://github.com/paruff/fawkes/commit/df825754c9bbcecb430aaeda69edf5513f66ce4d))
* **backstage:** scaffolder token reaches the catalog plugin-wide ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2583](https://github.com/paruff/fawkes/issues/2583)) ([b7c90f0](https://github.com/paruff/fawkes/commit/b7c90f0f6602e24ecc978583346138054b934967))
* **backstage:** scaffolder token reads the catalog for its template ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2582](https://github.com/paruff/fawkes/issues/2582)) ([5ef73d8](https://github.com/paruff/fawkes/commit/5ef73d84fcb80fa938f9ada5e3cce78696dd2fee))
* **ci:** a green golden-path-verification run means the planes passed ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2548](https://github.com/paruff/fawkes/issues/2548)) ([43fc7f0](https://github.com/paruff/fawkes/commit/43fc7f0af386d479fea4c39f47670a1a4ce59915))
* **dora:** count first run, keep 30 days, drop outage age bands ([#2485](https://github.com/paruff/fawkes/issues/2485)) ([f574653](https://github.com/paruff/fawkes/commit/f574653e1fc1c9b65b7f6d50f59b0020e2ef5438))
* **hooks:** move slow hooks to pre-push, derive CI mapping ([#2730](https://github.com/paruff/fawkes/issues/2730)) ([#2763](https://github.com/paruff/fawkes/issues/2763)) ([8f0f6f1](https://github.com/paruff/fawkes/commit/8f0f6f1c6db8dc3c5e0be5a28b7cc98ee65b811f))
* **ignite:** close three safety regressions ([#2481](https://github.com/paruff/fawkes/issues/2481)) ([c0398fd](https://github.com/paruff/fawkes/commit/c0398fd23c5aafa117c9119faf6554712cdba516))
* **make:** drop stale detect-secrets hook from lint-platform ([#2660](https://github.com/paruff/fawkes/issues/2660)) ([44327d6](https://github.com/paruff/fawkes/commit/44327d6e8bffb09093603de0723bb5d1683377b3))
* **mcp:** wire opsmate kubernetes/prometheus and observability servers ([#2640](https://github.com/paruff/fawkes/issues/2640)) ([e08cb1d](https://github.com/paruff/fawkes/commit/e08cb1d83065560d1b45153a108b9978c41d046f))
* **observability:** count first syncs in DORA sync rules ([#2533](https://github.com/paruff/fawkes/issues/2533)) ([4d15731](https://github.com/paruff/fawkes/commit/4d157316aac12a17e8c85d4c224077abf1d76097))
* **observability:** deliver Alertmanager alerts to the chat webhook ([#2496](https://github.com/paruff/fawkes/issues/2496)) ([e8d941d](https://github.com/paruff/fawkes/commit/e8d941d81a1e3dd2793618b2ac5c9fafb7e01c14))
* **observability:** give node-exporter a priority class ([#2515](https://github.com/paruff/fawkes/issues/2515)) ([c4bc43e](https://github.com/paruff/fawkes/commit/c4bc43e86162220135e0c556bcdef513c27c1685))
* **observability:** one fawkes-on-fawkes series per repo ([#2538](https://github.com/paruff/fawkes/issues/2538)) ([0c7982c](https://github.com/paruff/fawkes/commit/0c7982c286358b26ab1cfa9b9cfe325e2366105b))
* **observability:** scrape Argo CD on a new cluster ([#2499](https://github.com/paruff/fawkes/issues/2499)) ([4219b9c](https://github.com/paruff/fawkes/commit/4219b9cc30c38c961051fdb312b7fdb69dbde11f))
* **observability:** upgrade Grafana to 13.3.2 ([#2382](https://github.com/paruff/fawkes/issues/2382)) ([#2513](https://github.com/paruff/fawkes/issues/2513)) ([f291175](https://github.com/paruff/fawkes/commit/f291175d79c794afe9c69ba24d67531e942c2582))
* **opencode:** use v2 MCP config and track Serena project config ([#2576](https://github.com/paruff/fawkes/issues/2576)) ([21ab8f2](https://github.com/paruff/fawkes/commit/21ab8f201766ec19e8acf5228ef9c2f9f511147c))
* **otel:** give the node agent a priority class ([#2505](https://github.com/paruff/fawkes/issues/2505)) ([b97bbc4](https://github.com/paruff/fawkes/commit/b97bbc43abed01c6e0ee685e0c6daf3c9eb8e124)), closes [#2384](https://github.com/paruff/fawkes/issues/2384)
* **otel:** match container names with hyphens in filelog ([#2770](https://github.com/paruff/fawkes/issues/2770)) ([#2783](https://github.com/paruff/fawkes/issues/2783)) ([6550ebf](https://github.com/paruff/fawkes/commit/6550ebfa6e27684fa2a7c406438e297c0ca6b50e))
* **otel:** parse containerd CRI log lines in the filelog receiver ([#2770](https://github.com/paruff/fawkes/issues/2770)) ([#2781](https://github.com/paruff/fawkes/issues/2781)) ([0cddf24](https://github.com/paruff/fawkes/commit/0cddf240bb6550d47c467e7449c6c8e70e5fbaf5))
* **platform:** converge cert-manager, datahub, tekton, weaviate apps ([#2638](https://github.com/paruff/fawkes/issues/2638)) ([8116469](https://github.com/paruff/fawkes/commit/8116469b5bc5e0efff0dec8cee918fa3799ae9a7))
* **platform:** deploy weaviate and datahub apps to argocd namespace ([#2639](https://github.com/paruff/fawkes/issues/2639)) ([89324fd](https://github.com/paruff/fawkes/commit/89324fd579b1a9c93b718bd33d2b37933fc82f35)), closes [#2628](https://github.com/paruff/fawkes/issues/2628)
* **platform:** give Backstage plugins schemas, not databases ([#2657](https://github.com/paruff/fawkes/issues/2657)) ([5ee914f](https://github.com/paruff/fawkes/commit/5ee914fcff4cb3ef916d7a193524617275e1e3b8))
* **platform:** give Prometheus CPU/memory burst room to stop probe kills ([#2649](https://github.com/paruff/fawkes/issues/2649)) ([609c711](https://github.com/paruff/fawkes/commit/609c711e4d6d8b83423ccd557faf001c0ff6de74))
* **platform:** make datahub chart values render valid resources ([#2641](https://github.com/paruff/fawkes/issues/2641)) ([bdfddac](https://github.com/paruff/fawkes/commit/bdfddac4fa2983028058efeafd4ae1d82d983d4d)), closes [#2628](https://github.com/paruff/fawkes/issues/2628)
* **platform:** persist Backstage catalog in PostgreSQL ([#2654](https://github.com/paruff/fawkes/issues/2654)) ([d82d998](https://github.com/paruff/fawkes/commit/d82d9980cc599e915dee11d8214815a15adc12fa))
* **platform:** remove scaffold-check golden path ArgoCD cannot read ([#2652](https://github.com/paruff/fawkes/issues/2652)) ([360089f](https://github.com/paruff/fawkes/commit/360089fc890ccce076bf1c9a2621a74286f1d275))
* **scripts:** devex plane reads catalog-info.yaml from the reference repo ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2558](https://github.com/paruff/fawkes/issues/2558)) ([b4af442](https://github.com/paruff/fawkes/commit/b4af44225e1ca5b1efacbd337557485e261cc51a))
* **scripts:** gitops plane reads base/deployment.yaml ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2553](https://github.com/paruff/fawkes/issues/2553)) ([a945eb5](https://github.com/paruff/fawkes/commit/a945eb572f92e50180d200706e27f816d7933cf3))
* **scripts:** observability plane waits for the Loki port-forward ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2557](https://github.com/paruff/fawkes/issues/2557)) ([72a36ca](https://github.com/paruff/fawkes/commit/72a36ca27b071d2a2e3e81db5a8288e781e892f6))
* **scripts:** pipeline plane judges its own service's run ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2572](https://github.com/paruff/fawkes/issues/2572)) ([623a54b](https://github.com/paruff/fawkes/commit/623a54b191013f6b68f2ef872a86b77e32a078c4))
* **scripts:** progressive-delivery and observability planes ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2568](https://github.com/paruff/fawkes/issues/2568)) ([6fd1b63](https://github.com/paruff/fawkes/commit/6fd1b63e688772079302bd4131684f658147853a))
* **scripts:** resources and security planes find a Rollout ([#2554](https://github.com/paruff/fawkes/issues/2554)) ([72249c5](https://github.com/paruff/fawkes/commit/72249c55874db4570563b2b87f1432f8b66a51db))
* **scripts:** security plane verifies the signature with the signing key ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2562](https://github.com/paruff/fawkes/issues/2562)) ([5bf3de0](https://github.com/paruff/fawkes/commit/5bf3de0e50e85cd521759443acbb3b78759262ea))
* **scripts:** validate scripts read the Rollout, not a Deployment ([#2547](https://github.com/paruff/fawkes/issues/2547)) ([456e528](https://github.com/paruff/fawkes/commit/456e5288a9f2461d9f1ae2e4726dea73a8eab166))
* **scripts:** verification planes work on the NAS runner ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2567](https://github.com/paruff/fawkes/issues/2567)) ([5324b75](https://github.com/paruff/fawkes/commit/5324b75b535c754d7a8259db6e3cfe9c3a8130ad))
* **security:** harden the public GitHub webhook ([#2484](https://github.com/paruff/fawkes/issues/2484)) ([9e39d2e](https://github.com/paruff/fawkes/commit/9e39d2ec8a0c0009331e4205891ef6c97ce167f7))
* **skills:** drop delivery's dependency table (decision [#2744](https://github.com/paruff/fawkes/issues/2744)) ([#2751](https://github.com/paruff/fawkes/issues/2751)) ([1cf74db](https://github.com/paruff/fawkes/commit/1cf74db232f94497ddaa46524ffc1056f9a60bee))
* **skills:** ignore fenced code in lint Process section ([#2738](https://github.com/paruff/fawkes/issues/2738)) ([cdc4a91](https://github.com/paruff/fawkes/commit/cdc4a91233deec6d6cfa5179f78f50bc081cc086))
* **skills:** obs-bootstrap — drop inline Grafana login ([#2732](https://github.com/paruff/fawkes/issues/2732)) ([e5bbb7e](https://github.com/paruff/fawkes/commit/e5bbb7e6aba05f3850266345f8fb3a2c875839ef))
* **skills:** rename skill.md to SKILL.md, add frontmatter ([#2733](https://github.com/paruff/fawkes/issues/2733)) ([668d3e0](https://github.com/paruff/fawkes/commit/668d3e0b3b88361334bc3a478343cf338d86b41e))
* **tekton:** gitops-promote edits base/deployment.yaml when present ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2549](https://github.com/paruff/fawkes/issues/2549)) ([22bacaf](https://github.com/paruff/fawkes/commit/22bacafaa25479e4987f2d61d09938e0ef28d9b6))
* **tekton:** let the tekton Application report Synced ([#2501](https://github.com/paruff/fawkes/issues/2501)) ([3236a50](https://github.com/paruff/fawkes/commit/3236a50b3f60b84ff1d39b2f05a33e26e20c66d2))
* **templates:** drop allowedHosts from the publish:github step ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2585](https://github.com/paruff/fawkes/issues/2585)) ([298ea33](https://github.com/paruff/fawkes/commit/298ea33e1425853247ab65f3eb9dfba730b6db2a))
* **templates:** GHCR registry, no Harbor or Jenkinsfile refs ([#2542](https://github.com/paruff/fawkes/issues/2542)) ([c83bc03](https://github.com/paruff/fawkes/commit/c83bc030bd2c242865cc8382c736fa4b9603411a))
* **templates:** pass repoUrl to the skeleton render ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2584](https://github.com/paruff/fawkes/issues/2584)) ([a7953fc](https://github.com/paruff/fawkes/commit/a7953fc3eeff812367851a938d0962cd825a7847))
* **templates:** python-service falls back to the form default port ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2596](https://github.com/paruff/fawkes/issues/2596)) ([f943895](https://github.com/paruff/fawkes/commit/f943895b60e024588a61e2876b9461314d27c30d))
* **templates:** python-service publishes a public repo ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2590](https://github.com/paruff/fawkes/issues/2590)) ([48e261c](https://github.com/paruff/fawkes/commit/48e261c004fbd18e06dca18e1ed137a8158af25f))
* **test:** check the devsecops plane against the Tekton pipeline gates ([#2655](https://github.com/paruff/fawkes/issues/2655)) ([e676635](https://github.com/paruff/fawkes/commit/e676635febc2625d3fd28cbbd44fbe8c427a1030))
* **test:** correct AT-E1 harness defaults and AT-E1-012 bugs ([#2648](https://github.com/paruff/fawkes/issues/2648)) ([805bdee](https://github.com/paruff/fawkes/commit/805bdee63b568718e87b63413952fabbc6c62be4))
* **test:** delete the registry-check GHCR package after the plane test ([#2724](https://github.com/paruff/fawkes/issues/2724)) ([#2767](https://github.com/paruff/fawkes/issues/2767)) ([a38a0ad](https://github.com/paruff/fawkes/commit/a38a0adfc822c4ca239ce6246f6aa41d090d6d13))
* **test:** derive gitops plane root apps from platform/bootstrap ([#2651](https://github.com/paruff/fawkes/issues/2651)) ([c4bc569](https://github.com/paruff/fawkes/commit/c4bc5698e42ae1a06dde6fdb6266b3711e5b8084))
* **test:** pin coverage table to Python 3.13, align experimentation httpx ([#2662](https://github.com/paruff/fawkes/issues/2662)) ([92921ad](https://github.com/paruff/fawkes/commit/92921ad613986478eed2861d583086866b57adf2))
* **test:** remove false failures from make test-live ([#2724](https://github.com/paruff/fawkes/issues/2724)) ([#2766](https://github.com/paruff/fawkes/issues/2766)) ([15e5e3b](https://github.com/paruff/fawkes/commit/15e5e3b451b2ce10f27196f94c4e2eb097c9fff6))
* **test:** repair CI regressions from the property tests ([#2665](https://github.com/paruff/fawkes/issues/2665)) ([a2ef85f](https://github.com/paruff/fawkes/commit/a2ef85f7206fa818c9eee9625f5fe2d309347116))
* **tests:** drop stale DataHub version-pin exception ([#2625](https://github.com/paruff/fawkes/issues/2625)) ([5c5f4f2](https://github.com/paruff/fawkes/commit/5c5f4f2462967b7c2cf049631b3c6899320b4760))
* **test:** test the portal plane in-cluster via port-forward ([#2653](https://github.com/paruff/fawkes/issues/2653)) ([e01c433](https://github.com/paruff/fawkes/commit/e01c433a53b5b568b4e2b1c882b532ba381e1412))
* **test:** walk the Tekton delivery path in the platform-e2e scenario ([#2656](https://github.com/paruff/fawkes/issues/2656)) ([7c1bc95](https://github.com/paruff/fawkes/commit/7c1bc95477112f8b6fdbf810ca587a86d973cf4c))
* **vsm:** wrap the load-stages health check in text() ([#2370](https://github.com/paruff/fawkes/issues/2370)) ([#2575](https://github.com/paruff/fawkes/issues/2575)) ([0dde01b](https://github.com/paruff/fawkes/commit/0dde01b3125410166397b9b099563f2bf7ab15d5))


### Docs

* add SECRETS_SEALING_GUIDE.md for sealing 15 secrets ([#1797](https://github.com/paruff/fawkes/issues/1797)) ([#2621](https://github.com/paruff/fawkes/issues/2621)) ([bfa0c18](https://github.com/paruff/fawkes/commit/bfa0c1880351553ba7cba5fa08dbf0f1ccc3128f))
* add SERVICE_MONITOR_FIX.md for python-fawkes-path ServiceMonitor fix ([#2623](https://github.com/paruff/fawkes/issues/2623)) ([93203a3](https://github.com/paruff/fawkes/commit/93203a386c5134daddb0ab1a00a323d5edc13576))
* **adr:** ADR-041 proposes one LAN k3s cluster, NAS as storage ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2551](https://github.com/paruff/fawkes/issues/2551)) ([b41b567](https://github.com/paruff/fawkes/commit/b41b56793e1aca4964bff22ba948b544615d9329))
* **adr:** colima-lan joined k3s-lan as a worker ([#2770](https://github.com/paruff/fawkes/issues/2770)) ([#2779](https://github.com/paruff/fawkes/issues/2779)) ([d4c9601](https://github.com/paruff/fawkes/commit/d4c96012f1767ed6db4e3a2d4f331a6d1b8cbabf))
* **adr:** control plane on the Mac mini, NUC as tainted worker ([#2770](https://github.com/paruff/fawkes/issues/2770)) ([#2771](https://github.com/paruff/fawkes/issues/2771)) ([8bc345c](https://github.com/paruff/fawkes/commit/8bc345ceeb96e1817e44d7a2dc488459a1e3cd69))
* **adr:** NUC joined k3s-lan as tainted worker ([#2777](https://github.com/paruff/fawkes/issues/2777)) ([b24b9ab](https://github.com/paruff/fawkes/commit/b24b9ab90599122049bf0eb6a4271d31d68e8c89))
* **ai-sdlc:** inventory of namespace fawkes assumptions ([#2546](https://github.com/paruff/fawkes/issues/2546)) ([6f97aa5](https://github.com/paruff/fawkes/commit/6f97aa521ed882fe00099855ba2d46566a11130c))
* fix architecture drift - clarify monolith migration is planned not done ([#2616](https://github.com/paruff/fawkes/issues/2616)) ([b2e3923](https://github.com/paruff/fawkes/commit/b2e3923f849f08f184b3c8a8b8986606340ab1b0))
* **plan:** add verdicts for issues filed since 0904e2a9 ([#2502](https://github.com/paruff/fawkes/issues/2502)) ([1cdf1f0](https://github.com/paruff/fawkes/commit/1cdf1f03d69f85e310ffe60c406a269a27e98fb5))
* **plan:** order and route the work from 2026-12-01 ([#2524](https://github.com/paruff/fawkes/issues/2524)) ([4845044](https://github.com/paruff/fawkes/commit/4845044d6c76921bd1e430a540bd63e391e61816))
* **plan:** restore the first-syncs verification entry ([#2536](https://github.com/paruff/fawkes/issues/2536)) ([4943841](https://github.com/paruff/fawkes/commit/494384154ccbbe8085f8c251348eb8e1cfd4cf01))
* reconcile status claims with their sources ([#2684](https://github.com/paruff/fawkes/issues/2684)) ([5bcb195](https://github.com/paruff/fawkes/commit/5bcb1952f7e934652fe1b4a930f4f6320d8b72e4))
* **runbooks:** golden-paths does not adopt, orphan-delete needed ([#2545](https://github.com/paruff/fawkes/issues/2545)) ([9dfd923](https://github.com/paruff/fawkes/commit/9dfd923ceddfe0711e70ca866f692e0463877908))
* **runbooks:** hand python-fawkes-path to golden-paths ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2544](https://github.com/paruff/fawkes/issues/2544)) ([f67502b](https://github.com/paruff/fawkes/commit/f67502b0ccfc7997f0a11a80956641f3b2eb752a))
* **runbooks:** port-forward RBAC for the verifier ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2569](https://github.com/paruff/fawkes/issues/2569)) ([d4862cf](https://github.com/paruff/fawkes/commit/d4862cf19e1b0b62ba000363e18fe6cd63c08260))
* **runbooks:** verifier RBAC for Loki and the Backstage token ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2571](https://github.com/paruff/fawkes/issues/2571)) ([fdd6e49](https://github.com/paruff/fawkes/commit/fdd6e49eff233e229226344c67b998b035d29b1b))
* say DevLake is removed in the agent instructions ([#2540](https://github.com/paruff/fawkes/issues/2540)) ([07c8727](https://github.com/paruff/fawkes/commit/07c87273730d43c5c31901811ee5b59540b54c9a))
* scaffold failure table, preflight, runbook, MCP setup ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2598](https://github.com/paruff/fawkes/issues/2598)) ([439d712](https://github.com/paruff/fawkes/commit/439d712e26ec795074f8fba638cba6aead7a0c01))
* **version-currency:** record cert-manager AKS verification ([#2609](https://github.com/paruff/fawkes/issues/2609)) ([4f995db](https://github.com/paruff/fawkes/commit/4f995db4d61851f380b2853d46502e573aa047d3))


### Changed

* **skills:** retire service-blueprint (decision [#2744](https://github.com/paruff/fawkes/issues/2744)) ([#2750](https://github.com/paruff/fawkes/issues/2750)) ([e78e9b3](https://github.com/paruff/fawkes/commit/e78e9b34d213a7d0a6363ccb2a3dd54156cf3c3a))
* **skills:** validate inputs in three skills ([#2731](https://github.com/paruff/fawkes/issues/2731)) ([07b1f19](https://github.com/paruff/fawkes/commit/07b1f1982cbb1c34008916cfe1ec559d2e9f565a))
* **test:** move smoke tests out of tests/bdd, correct KL-05/KL-19 ([#2658](https://github.com/paruff/fawkes/issues/2658)) ([97762fd](https://github.com/paruff/fawkes/commit/97762fdc1a80c4915963d553e70aaddd70955484))
* **test:** name AT-E1 scripts and targets for their plane ([#2650](https://github.com/paruff/fawkes/issues/2650)) ([60ec8e0](https://github.com/paruff/fawkes/commit/60ec8e0c3d9f4d2dea7186977608b8e5fd571ca0))


### Chores

* **base-images:** upgrade nginx, distroless, node, temurin, maven ([#2611](https://github.com/paruff/fawkes/issues/2611)) ([2f9ab78](https://github.com/paruff/fawkes/commit/2f9ab789a3f6f75204c88c9992fa324fc8710226))
* **cert-manager:** upgrade to v1.21.3 ([#2608](https://github.com/paruff/fawkes/issues/2608)) ([b6dfc02](https://github.com/paruff/fawkes/commit/b6dfc02a5f07ae49e1406f32bf207d2ab90a9aa1))
* **deps-dev:** bump boto3 from 1.43.123 to 1.44.9 ([#2488](https://github.com/paruff/fawkes/issues/2488)) ([2d579ac](https://github.com/paruff/fawkes/commit/2d579ac8777129e094f19a43bcb3eb33c828c81d))
* **deps-dev:** bump cross-spawn ([#2535](https://github.com/paruff/fawkes/issues/2535)) ([90a5104](https://github.com/paruff/fawkes/commit/90a51040cf00a171944a0299d683c52e34770e36))
* **deps-dev:** bump ipython from 9.18.1 to 9.19.1 ([#2491](https://github.com/paruff/fawkes/issues/2491)) ([8231971](https://github.com/paruff/fawkes/commit/82319711ef5ca633e5c34feaec80e030693ff8e6))
* **deps-dev:** bump minimatch ([#2539](https://github.com/paruff/fawkes/issues/2539)) ([9bb6356](https://github.com/paruff/fawkes/commit/9bb6356cf485716ac75b3ea54e52cf25e044da84))
* **deps-dev:** bump pytest-asyncio from 1.4.1.post1 to 1.5.0 ([#2489](https://github.com/paruff/fawkes/issues/2489)) ([a7f77d3](https://github.com/paruff/fawkes/commit/a7f77d353fd753387d374db232a564cfd14c7291))
* **deps-dev:** bump redis from 8.1.0 to 8.2.0 ([#2490](https://github.com/paruff/fawkes/issues/2490)) ([cc8c562](https://github.com/paruff/fawkes/commit/cc8c562ad80312eed63c9cb9a9f57ee722ac5bb9))
* **deps-dev:** bump terser ([#2541](https://github.com/paruff/fawkes/issues/2541)) ([8b709be](https://github.com/paruff/fawkes/commit/8b709be7b9a6b0a1dcf7b9655f2e11e466d6755e))
* **deps:** bump actions/setup-go from 7.0.0 to 7.1.0 ([#2494](https://github.com/paruff/fawkes/issues/2494)) ([ea5a1a7](https://github.com/paruff/fawkes/commit/ea5a1a70935eb5fb54a53e5897721accd82191b1))
* **deps:** bump anomalyco/opencode/github from 2.3.0 to 2.4.0 ([#2493](https://github.com/paruff/fawkes/issues/2493)) ([7fc6964](https://github.com/paruff/fawkes/commit/7fc69649fbdb1ca6d85b5274dfa1bcfd59a37f33))
* **deps:** bump github/codeql-action/upload-sarif ([#2492](https://github.com/paruff/fawkes/issues/2492)) ([6ed41f1](https://github.com/paruff/fawkes/commit/6ed41f13116a083ec1aa8db2ef8a508c5f12faa5))
* **deps:** bump py-cov-action/python-coverage-comment-action ([#2495](https://github.com/paruff/fawkes/issues/2495)) ([94ebf06](https://github.com/paruff/fawkes/commit/94ebf06ab8c70f02ed99b70e15af6d93e9c4950e))
* **deps:** bump the python-patch group with 4 updates ([#2487](https://github.com/paruff/fawkes/issues/2487)) ([555d551](https://github.com/paruff/fawkes/commit/555d55139793a0ca4a43b695137e056cb4593cbb))
* **devcontainer:** bump fawkes-space to 3.2.0 ([#2646](https://github.com/paruff/fawkes/issues/2646)) ([9f296bf](https://github.com/paruff/fawkes/commit/9f296bf2595715a4eaf612ec47c1764e63255121))
* **dora-metrics:** update image tag to 986b609 ([#2637](https://github.com/paruff/fawkes/issues/2637)) ([2d33ed1](https://github.com/paruff/fawkes/commit/2d33ed1d96d94017665dd63ecedd8d30c12783b8))
* **dora-metrics:** update image tag to f398001 ([#2537](https://github.com/paruff/fawkes/issues/2537)) ([df8b5e4](https://github.com/paruff/fawkes/commit/df8b5e4c9805ef369ec00810dfd631acfd948c57))
* **extensions:** upgrade Weaviate 16.8.8-&gt;17.9.0, DataHub 0.4.26-&gt;1.1.13 ([#2392](https://github.com/paruff/fawkes/issues/2392)) ([#2613](https://github.com/paruff/fawkes/issues/2613)) ([67d2256](https://github.com/paruff/fawkes/commit/67d2256b5f324efee25ff17525c377293151927b))
* **extensions:** upgrade Weaviate 16.8.8-&gt;17.9.0, DataHub 0.4.26-&gt;1.1.13 ([#2392](https://github.com/paruff/fawkes/issues/2392)) ([#2620](https://github.com/paruff/fawkes/issues/2620)) ([40fe8cf](https://github.com/paruff/fawkes/commit/40fe8cfa0a9a88b6b3e812bbb3b174fe659cc176))
* **hooks:** commit-stage hooks alert, scripts/fix.sh fixes ([#2354](https://github.com/paruff/fawkes/issues/2354)) ([#2604](https://github.com/paruff/fawkes/issues/2604)) ([d903ac8](https://github.com/paruff/fawkes/commit/d903ac880da5dc116764c62112b8261a19069dbe))
* **lint:** one Ruff version everywhere, enforced by a test ([#2352](https://github.com/paruff/fawkes/issues/2352)) ([#2556](https://github.com/paruff/fawkes/issues/2556)) ([dfbbb1a](https://github.com/paruff/fawkes/commit/dfbbb1a9086879f89454bcb0d5dcaef67a1ac98b))
* **observability:** move Tempo and Loki to community charts ([#2512](https://github.com/paruff/fawkes/issues/2512)) ([3a29435](https://github.com/paruff/fawkes/commit/3a29435726f51d7ef91b1294fb43705bd2d7b416))
* **observability:** replace stale OpenSearch refs with Loki, park DataHub ([#2643](https://github.com/paruff/fawkes/issues/2643)) ([90e483f](https://github.com/paruff/fawkes/commit/90e483fa8d45be805775efc7942ac64b82c9376b))
* **opencode:** prune agent plugins and MCP servers ([#2606](https://github.com/paruff/fawkes/issues/2606)) ([c5dbfac](https://github.com/paruff/fawkes/commit/c5dbfacd7a4615a886c8208679a5308621584ba8))
* **otel:** collector chart 0.182.0 with its own image ([#2504](https://github.com/paruff/fawkes/issues/2504)) ([dbd3e2a](https://github.com/paruff/fawkes/commit/dbd3e2aa01468d2adc485b72060b621e3f777553)), closes [#2384](https://github.com/paruff/fawkes/issues/2384)
* **platform:** remove retired DevLake and Jenkins manifests ([#2312](https://github.com/paruff/fawkes/issues/2312)) ([#2685](https://github.com/paruff/fawkes/issues/2685)) ([ab21bb9](https://github.com/paruff/fawkes/commit/ab21bb913d4598387d0f2754d788ff6b2ae16e83))
* **prometheus:** remove the unused MVP values file ([#2486](https://github.com/paruff/fawkes/issues/2486)) ([a232df2](https://github.com/paruff/fawkes/commit/a232df27a2a8b76b7b2d35c591749bb313d9931f))
* **sonarqube:** upgrade to 2026.5 and drop stale values ([#2517](https://github.com/paruff/fawkes/issues/2517)) ([577c8ab](https://github.com/paruff/fawkes/commit/577c8ab0276aaad8ae4dd51c40035caad667056b))
* **tekton:** upgrade Pipelines to 1.18.0 and Triggers to 0.38.0 ([#2516](https://github.com/paruff/fawkes/issues/2516)) ([d1a3c6b](https://github.com/paruff/fawkes/commit/d1a3c6b82c38f140bcfb6e70d793bfe9af3e3545))

## [0.3.165](https://github.com/paruff/fawkes/compare/v0.3.164...v0.3.165) (2026-11-29)


### Added

* **observability:** DORA rules and panels per service ([#2314](https://github.com/paruff/fawkes/issues/2314)) ([#2406](https://github.com/paruff/fawkes/issues/2406)) ([b7175c4](https://github.com/paruff/fawkes/commit/b7175c4871ee381e993031583450eebd2823500a))
* **observability:** lead time per service ([#2314](https://github.com/paruff/fawkes/issues/2314)) ([#2408](https://github.com/paruff/fawkes/issues/2408)) ([0f1a386](https://github.com/paruff/fawkes/commit/0f1a386220c102261efae266c99addce49a386c1))
* **postgresql:** move the shared dev database to PostgreSQL 18 ([#2430](https://github.com/paruff/fawkes/issues/2430)) ([dc906bb](https://github.com/paruff/fawkes/commit/dc906bb8eee99f20c17276e33f82749ea102c04f))
* **security:** close Alpha gaps: dashboards, credentials, webhook ([#2417](https://github.com/paruff/fawkes/issues/2417)) ([efa5b0c](https://github.com/paruff/fawkes/commit/efa5b0cd7788042bcaf08b8c6b52a31fafd09c66))


### Fixed

* **azure:** drop unused state account, state backup gap ([#2459](https://github.com/paruff/fawkes/issues/2459)) ([4a3dbc6](https://github.com/paruff/fawkes/commit/4a3dbc634e2cca140976e76146ee5559f8db1cf8))
* **backstage:** chart 2.11.0 and image 1.55.2 ([#2424](https://github.com/paruff/fawkes/issues/2424)) ([02f008a](https://github.com/paruff/fawkes/commit/02f008a94f5b820edd80f8c5b544f8737ab9dfac))
* **backstage:** remove the public ingress ([#2428](https://github.com/paruff/fawkes/issues/2428)) ([1cb5f44](https://github.com/paruff/fawkes/commit/1cb5f44ff0e09b087098acfa35963a0a1253f463))
* **design-system:** check suite tokens and use Red 700 danger ([#2311](https://github.com/paruff/fawkes/issues/2311)) ([#2405](https://github.com/paruff/fawkes/issues/2405)) ([66f48d9](https://github.com/paruff/fawkes/commit/66f48d9ac1fdadacf07ad26e1127dcd3596a15fe))
* **dora:** 30-day lead time; label open outage age ([#2461](https://github.com/paruff/fawkes/issues/2461)) ([d43c6f6](https://github.com/paruff/fawkes/commit/d43c6f6646baffb3d2b6c5b03a0fd3ed990b033d))
* **dora:** rename outage age; hide passwords in --access ([#2465](https://github.com/paruff/fawkes/issues/2465)) ([b3f7a0d](https://github.com/paruff/fawkes/commit/b3f7a0d4dd9facaaeaaca8e0d0ed3b17a6fb95d7))
* **eso:** upgrade External Secrets to 2.15.0 and v1 APIs ([#2426](https://github.com/paruff/fawkes/issues/2426)) ([e205b31](https://github.com/paruff/fawkes/commit/e205b31c73ede080912c1690ce2f39837f02a2e6))
* **ignite:** Azure provisioning needs no hand steps ([#2434](https://github.com/paruff/fawkes/issues/2434)) ([f1f7032](https://github.com/paruff/fawkes/commit/f1f7032639bd80b2e64a53b7f83285286dcd00fc))
* **ignite:** check write access to the Azure state ([#2435](https://github.com/paruff/fawkes/issues/2435)) ([579655b](https://github.com/paruff/fawkes/commit/579655bbd0373da164b477c22115e63191a9eed3))
* **ignite:** destroy reliably skips the user pool drain ([#2436](https://github.com/paruff/fawkes/issues/2436)) ([c0973c4](https://github.com/paruff/fawkes/commit/c0973c48b65ada067ce2651cad6753d16017e94f))
* **ignite:** plan the destroy before removing the node pool from state ([#2480](https://github.com/paruff/fawkes/issues/2480)) ([440d0fa](https://github.com/paruff/fawkes/commit/440d0fa294385284fecb9f9cc3d4a098671e81b8))
* **ignite:** stop on errors, confirm cleanup, hide passwords ([#2458](https://github.com/paruff/fawkes/issues/2458)) ([434640c](https://github.com/paruff/fawkes/commit/434640ce6e07f9def6418bf0c35410cc3de3feae))
* **infra:** raise Argo CD controller memory limit to 2Gi ([#2371](https://github.com/paruff/fawkes/issues/2371)) ([#2416](https://github.com/paruff/fawkes/issues/2416)) ([7f776a6](https://github.com/paruff/fawkes/commit/7f776a6b68fa80a8d3a4ef3522b917729ba86be7))
* **ingress:** delete the unused Azure ingress-nginx variant ([#2429](https://github.com/paruff/fawkes/issues/2429)) ([79f7c1f](https://github.com/paruff/fawkes/commit/79f7c1fc38ce2936eb540016d9539c8219111a14))
* **ingress:** pin every ingress-nginx copy to 4.15.1 ([#2423](https://github.com/paruff/fawkes/issues/2423)) ([a03e269](https://github.com/paruff/fawkes/commit/a03e26976ed6b78df3d17afd9cb054acfd913104))
* **kyverno:** make the namespace generate policies work ([#2431](https://github.com/paruff/fawkes/issues/2431)) ([276cfc6](https://github.com/paruff/fawkes/commit/276cfc6f72aff69b5bb4bfb50dc750632ce97a2b))
* **kyverno:** upgrade chart to 3.9.2 ([#2427](https://github.com/paruff/fawkes/issues/2427)) ([21afc77](https://github.com/paruff/fawkes/commit/21afc7754b3ba4ec8c359c61d68ecae23f1213a9))
* **observability:** one DORA dashboard fed by fawkes's rules ([#2310](https://github.com/paruff/fawkes/issues/2310)) ([#2400](https://github.com/paruff/fawkes/issues/2400)) ([ec4f918](https://github.com/paruff/fawkes/commit/ec4f918c06d4bbdaca195e9aae8beae95623e595))
* **platform:** do not abort a healthy canary on empty data ([#2322](https://github.com/paruff/fawkes/issues/2322)) ([#2403](https://github.com/paruff/fawkes/issues/2403)) ([ac790b4](https://github.com/paruff/fawkes/commit/ac790b4311748040deda6e0279e85608e0ff6a66))
* **platform:** make the webhook reach its interceptors ([#2421](https://github.com/paruff/fawkes/issues/2421)) ([f986300](https://github.com/paruff/fawkes/commit/f986300652d2531526cae0f30e18f4a270c91e21))
* **platform:** remove unapplied Grafana release pinned to latest ([#2382](https://github.com/paruff/fawkes/issues/2382)) ([#2410](https://github.com/paruff/fawkes/issues/2410)) ([5ac1c17](https://github.com/paruff/fawkes/commit/5ac1c17abd16fa94f01da257f93f4f8efeb5e367))
* **platform:** stop ApplicationSets deleting Applications ([#2323](https://github.com/paruff/fawkes/issues/2323)) ([#2364](https://github.com/paruff/fawkes/issues/2364)) ([2db8ef0](https://github.com/paruff/fawkes/commit/2db8ef0471c91d7b686f80ab85c85d25ed8d2243))
* **postgresql:** allow drains while there is one instance ([#2460](https://github.com/paruff/fawkes/issues/2460)) ([363f526](https://github.com/paruff/fawkes/commit/363f526d18f679c2a93b5dfb703d3feec8c53874))
* **postgresql:** CloudNativePG 0.29.2 and PostgreSQL 17.12 ([#2425](https://github.com/paruff/fawkes/issues/2425)) ([7be7a69](https://github.com/paruff/fawkes/commit/7be7a6964ed439e3a8fbab1a71ea503ee4cbe5e9))
* **security:** refuse requests when a secret is not configured ([#2463](https://github.com/paruff/fawkes/issues/2463)) ([df4c380](https://github.com/paruff/fawkes/commit/df4c380624c3fb4b5a34d049298e4e14df40ec96))
* **services:** images build, migrate and report database health ([#2470](https://github.com/paruff/fawkes/issues/2470)) ([8006544](https://github.com/paruff/fawkes/commit/8006544e8cdf431ce3297b5706a91b86bca58e00))
* **services:** nps and devex accept times on Postgres ([#2468](https://github.com/paruff/fawkes/issues/2468)) ([ac82c92](https://github.com/paruff/fawkes/commit/ac82c927768aec87cce70a3c5aaab45db262c8f2))
* **space-metrics:** accept aware datetimes on Postgres ([#2466](https://github.com/paruff/fawkes/issues/2466)) ([bc7591a](https://github.com/paruff/fawkes/commit/bc7591aba054634efc065fb683ab92580ae46559))
* **space-metrics:** hide errors and pin the fixed image ([#2469](https://github.com/paruff/fawkes/issues/2469)) ([2b64dce](https://github.com/paruff/fawkes/commit/2b64dcec32bb067d3ac2f29388a4cde8c37f694d))
* **space-metrics:** report zeros and errors, hide tiny samples ([#2462](https://github.com/paruff/fawkes/issues/2462)) ([814f53e](https://github.com/paruff/fawkes/commit/814f53e45f4b4944898708d9fa09946778fc41c4))
* **tekton:** drop the unused volume claim that hung syncs ([#2422](https://github.com/paruff/fawkes/issues/2422)) ([fa3b07c](https://github.com/paruff/fawkes/commit/fa3b07cbbb658ecb235bc783f81ceedbc51e7d49)), closes [#1804](https://github.com/paruff/fawkes/issues/1804)
* **templates:** commit Node.js lock files for npm ci ([#2472](https://github.com/paruff/fawkes/issues/2472)) ([58e4513](https://github.com/paruff/fawkes/commit/58e45130a02b606e3df6491617b3977380f84626))
* **templates:** scan new services with uFawkesPipe, not a stub ([#2451](https://github.com/paruff/fawkes/issues/2451)) ([8175d06](https://github.com/paruff/fawkes/commit/8175d067c1191325b17785c30f65b1bf0c7cb1c6))


### Docs

* **adr:** amend ADR-039 to match what phase 1 built ([#2299](https://github.com/paruff/fawkes/issues/2299)) ([#2369](https://github.com/paruff/fawkes/issues/2369)) ([febe2c7](https://github.com/paruff/fawkes/commit/febe2c7b5aadb7d262bea0b35b2c297289a0ea63))
* **adr:** inventory stack versions and propose ADR-040 ([#2366](https://github.com/paruff/fawkes/issues/2366)) ([#2395](https://github.com/paruff/fawkes/issues/2395)) ([e9afe1b](https://github.com/paruff/fawkes/commit/e9afe1bec31ed62f6fb33dc7e63054bace32ed40))
* **ci:** baseline, uFawkesPipe mapping and CI optimization plan ([#2441](https://github.com/paruff/fawkes/issues/2441)) ([b6b82ab](https://github.com/paruff/fawkes/commit/b6b82abbd5e3699f6222a2e888cd256a0130565d))
* drop retired parts and names from docs and Makefile ([#2312](https://github.com/paruff/fawkes/issues/2312)) ([#2402](https://github.com/paruff/fawkes/issues/2402)) ([2dcf3cc](https://github.com/paruff/fawkes/commit/2dcf3ccfbba477783301cf907f32706d1de6b6a7))
* **gateway:** plan the move to Envoy Gateway ([#2432](https://github.com/paruff/fawkes/issues/2432)) ([092fb05](https://github.com/paruff/fawkes/commit/092fb058cef3254199765f4a9fcb6f6408b9a0e2))
* **metrics:** document the Change Failure Rate method ([#1948](https://github.com/paruff/fawkes/issues/1948)) ([#2404](https://github.com/paruff/fawkes/issues/2404)) ([da5de9e](https://github.com/paruff/fawkes/commit/da5de9e7351a8fd2b17df95fbabbaf337d9970ca))
* scope the README's claims to Alpha ([#2420](https://github.com/paruff/fawkes/issues/2420)) ([688cd61](https://github.com/paruff/fawkes/commit/688cd61fd712352852d82955eb8cc68867ab1e43))
* **security:** stop pointing adopters at the stub workflow ([#2452](https://github.com/paruff/fawkes/issues/2452)) ([3e71687](https://github.com/paruff/fawkes/commit/3e7168708cd67130d113ac543903c777b6148f23))


### Chores

* **deps:** bump the npm_and_yarn group across 3 directories with 3 updates ([#2476](https://github.com/paruff/fawkes/issues/2476)) ([d5311b3](https://github.com/paruff/fawkes/commit/d5311b37a1f6e7030dff60b06f3ca113eae62ebe))
* **infra:** pin Kubernetes 1.37 on every cluster definition ([#2433](https://github.com/paruff/fawkes/issues/2433)) ([14a3c89](https://github.com/paruff/fawkes/commit/14a3c894aa65d3072a6e846b8406e696a1fd1141))
* **infra:** pin one version per Terraform provider and module ([#2457](https://github.com/paruff/fawkes/issues/2457)) ([2ec1dc6](https://github.com/paruff/fawkes/commit/2ec1dc663b692043289389d4ea5ca9845b197fa2))
* **platform:** pin Argo CD chart 10.20.0 everywhere ([#2371](https://github.com/paruff/fawkes/issues/2371)) ([#2409](https://github.com/paruff/fawkes/issues/2409)) ([cf5d8e8](https://github.com/paruff/fawkes/commit/cf5d8e84e1274be0a473641a0c501be270cba247))
* **platform:** remove DevLake and its tests ([#2312](https://github.com/paruff/fawkes/issues/2312)) ([#2407](https://github.com/paruff/fawkes/issues/2407)) ([e192e54](https://github.com/paruff/fawkes/commit/e192e546d964e33f6c6fabd296bab7be6ec462c0))
* **renovate:** add config for pins Dependabot cannot read ([#2386](https://github.com/paruff/fawkes/issues/2386)) ([#2399](https://github.com/paruff/fawkes/issues/2399)) ([e91aee3](https://github.com/paruff/fawkes/commit/e91aee391b8ce6fc9c8bc14e3993ba31f4ddd53a))
* **scripts:** delete the old copy of ignite.sh ([#2464](https://github.com/paruff/fawkes/issues/2464)) ([dd51c8f](https://github.com/paruff/fawkes/commit/dd51c8f8a316054b2c41c6c471039608f6dda55a))
* **scripts:** delete unused emit-dora-event.sh ([#2344](https://github.com/paruff/fawkes/issues/2344)) ([#2401](https://github.com/paruff/fawkes/issues/2401)) ([b54ac84](https://github.com/paruff/fawkes/commit/b54ac84174d3dcdd9ba0968746e3497917fe2059))

## [0.3.164](https://github.com/paruff/fawkes/compare/v0.3.163...v0.3.164) (2026-11-27)


### Added

* **common:** add database session helper ([#2299](https://github.com/paruff/fawkes/issues/2299)) ([#2359](https://github.com/paruff/fawkes/issues/2359)) ([4d61910](https://github.com/paruff/fawkes/commit/4d6191049f92d3ddbf62f9d293f5f624fea82ace))
* **common:** add environment settings base class ([#2299](https://github.com/paruff/fawkes/issues/2299)) ([#2358](https://github.com/paruff/fawkes/issues/2358)) ([55a43f5](https://github.com/paruff/fawkes/commit/55a43f5d17249d10d39759ac8cb4d1e835999780))
* **common:** add Prometheus /metrics route helper ([#2299](https://github.com/paruff/fawkes/issues/2299)) ([#2360](https://github.com/paruff/fawkes/issues/2360)) ([a320a3f](https://github.com/paruff/fawkes/commit/a320a3f019852e414dee2038a7c9078d5501c06f))
* **common:** add shared log format and pin drift test ([#2299](https://github.com/paruff/fawkes/issues/2299)) ([#2361](https://github.com/paruff/fawkes/issues/2361)) ([6cc8181](https://github.com/paruff/fawkes/commit/6cc8181b1b38aa162e0dea309d0544d3c2ff91b7))
* **devex:** scaffold fawkes-devex-service ([#2299](https://github.com/paruff/fawkes/issues/2299)) ([#2363](https://github.com/paruff/fawkes/issues/2363)) ([300f44f](https://github.com/paruff/fawkes/commit/300f44f13eb45ae0167cedfb5a352a2054d9f979))
* **shift-left:** keep this clone's git hooks in step with the hook config ([#2231](https://github.com/paruff/fawkes/issues/2231)) ([7cfc58d](https://github.com/paruff/fawkes/commit/7cfc58d96c3c8aba372eb4050fa110dbd386d2f6))
* **telemetry:** scaffold fawkes-telemetry-engine ([#2299](https://github.com/paruff/fawkes/issues/2299)) ([#2362](https://github.com/paruff/fawkes/issues/2362)) ([0c1cc37](https://github.com/paruff/fawkes/commit/0c1cc37c5105a2f35817d19631ad7cb79fede36b))
* **types:** add a mypy type check over services/ and extensions/ ([#2226](https://github.com/paruff/fawkes/issues/2226)) ([72d93d3](https://github.com/paruff/fawkes/commit/72d93d3239ac475bf75124556ec3a5efeb065a08))
* **types:** type-check design-system, and run CI on design-system changes ([#2228](https://github.com/paruff/fawkes/issues/2228)) ([120116f](https://github.com/paruff/fawkes/commit/120116ff7ff90aff847f5aa78ee47c9b3449abaa))


### Fixed

* **ci:** deploy-marker fails without a commit SHA or pipeline URL (AF-14) ([#2331](https://github.com/paruff/fawkes/issues/2331)) ([f41c8fd](https://github.com/paruff/fawkes/commit/f41c8fd191f900dd1ae65288f7696c768f8d132b))
* **ci:** mark PR comments informational; stop swallowing curl ([#180](https://github.com/paruff/fawkes/issues/180)) ([#2240](https://github.com/paruff/fawkes/issues/2240)) ([e5ae173](https://github.com/paruff/fawkes/commit/e5ae17370d76fd9a5b0e5e7420ccc576b7c5bd24))
* **ci:** remove silent passes from the scan, hook and signing gates ([#180](https://github.com/paruff/fawkes/issues/180)) ([#2239](https://github.com/paruff/fawkes/issues/2239)) ([f795511](https://github.com/paruff/fawkes/commit/f795511775b432404293ca24a916bb0383e9dc79))
* **ci:** skip artifact-chain for dependabot by PR author, not actor ([#2329](https://github.com/paruff/fawkes/issues/2329)) ([658e849](https://github.com/paruff/fawkes/commit/658e849220c867506d762192a7ecd014ed8ebd9b))
* **dora-metrics:** refresh off the request path, never report a failure as zero ([#2319](https://github.com/paruff/fawkes/issues/2319)) ([#2320](https://github.com/paruff/fawkes/issues/2320)) ([9b4559c](https://github.com/paruff/fawkes/commit/9b4559c514d049c8c0b67262eeefb3c96014c292))
* **scripts:** emit-dora-event.sh posts deploy markers to dora-api (AF-15) ([#2330](https://github.com/paruff/fawkes/issues/2330)) ([55f5020](https://github.com/paruff/fawkes/commit/55f502043fd959b502a0717d87119070ccb8daf9))
* **security:** turn gitleaks default rules back on ([#2350](https://github.com/paruff/fawkes/issues/2350)) ([50e26a5](https://github.com/paruff/fawkes/commit/50e26a57d34e8a6438b5b80a89e1cde4fe83e9da))
* **security:** untrack .kube.local.yaml and document incident ([#684](https://github.com/paruff/fawkes/issues/684)) ([#2251](https://github.com/paruff/fawkes/issues/2251)) ([918f2b1](https://github.com/paruff/fawkes/commit/918f2b155b851291840af105417da3a0e8784657))
* **services:** bump psycopg2-binary to 2.9.10 for Python 3.13 ([#2328](https://github.com/paruff/fawkes/issues/2328)) ([af369aa](https://github.com/paruff/fawkes/commit/af369aa1416cf2f5ec6be8c902f3b424826f1841))
* **templates:** fix security contact, placeholder template, PR gate commands ([#2238](https://github.com/paruff/fawkes/issues/2238)) ([5e7133b](https://github.com/paruff/fawkes/commit/5e7133b7fd965040619674979a4210467a6535fe))
* **tests:** BDD security steps use Pipe's scan, not the deleted copy ([#2327](https://github.com/paruff/fawkes/issues/2327)) ([3e05ca3](https://github.com/paruff/fawkes/commit/3e05ca35e99d1936ab655607f2181b92f7873695))
* **types:** restore the mypy hook dropped when [#2228](https://github.com/paruff/fawkes/issues/2228) merged ([#2230](https://github.com/paruff/fawkes/issues/2230)) ([2a2ba25](https://github.com/paruff/fawkes/commit/2a2ba25c7400e446477bdc32dd25a6d5887a327a))


### Docs

* **adr:** ADR-039 proposes the monolith and services/common layout ([#2299](https://github.com/paruff/fawkes/issues/2299)) ([#2321](https://github.com/paruff/fawkes/issues/2321)) ([f08f1da](https://github.com/paruff/fawkes/commit/f08f1da78c186241a921d2c103ef71822a883bd4))
* **ai-sdlc:** phased plan for the path to Beta ([#2305](https://github.com/paruff/fawkes/issues/2305)) ([5d71a0c](https://github.com/paruff/fawkes/commit/5d71a0c3b60ac8728f2f87fc11b145c4f02398b0))
* **ai-sdlc:** redefine Beta around a first adopter ([#2298](https://github.com/paruff/fawkes/issues/2298)) ([#2357](https://github.com/paruff/fawkes/issues/2357)) ([50a0015](https://github.com/paruff/fawkes/commit/50a001587ca2574cadda170721d8bdf0e9dd4b93))
* **design:** DESIGN.md, REVIEW.md and the Project 7 workflow ([#2267](https://github.com/paruff/fawkes/issues/2267)) ([0161569](https://github.com/paruff/fawkes/commit/0161569c7eaf429d6fd4de1ccd34587ed732175a))
* **docs:** Alpha spec records the DORA dashboard and token gaps ([#2314](https://github.com/paruff/fawkes/issues/2314)) ([#2315](https://github.com/paruff/fawkes/issues/2315)) ([269b4e2](https://github.com/paruff/fawkes/commit/269b4e2e40e1c30c6d4e7011353bd604e74b0550))
* **docs:** interfaces, pipeline invariants and make commands ([#2307](https://github.com/paruff/fawkes/issues/2307)) ([73dfd53](https://github.com/paruff/fawkes/commit/73dfd5334f8972d63d6a1cbac5b4a7fb7e2c1500))
* **docs:** pin survey of services/*/requirements.txt ([#2299](https://github.com/paruff/fawkes/issues/2299)) ([#2317](https://github.com/paruff/fawkes/issues/2317)) ([c252653](https://github.com/paruff/fawkes/commit/c252653697990d74dfc7e2284892de228dc8fa87))
* **governance:** add CODE_OF_CONDUCT, SECURITY.md, expand FUNDING.yml ([#2234](https://github.com/paruff/fawkes/issues/2234)) ([612f17e](https://github.com/paruff/fawkes/commit/612f17e86b9cc1fddbdc83c1396adb7bc31cf9bb))
* **pr-template:** add standardized PR template ([#2236](https://github.com/paruff/fawkes/issues/2236)) ([5e5e552](https://github.com/paruff/fawkes/commit/5e5e5522ebf52bdcaf61de2ea76849c5658fda6f))


### Chores

* **ci:** adopt Pipe v1.15.0-beta.1; drop unused local copies ([#181](https://github.com/paruff/fawkes/issues/181)) ([#2241](https://github.com/paruff/fawkes/issues/2241)) ([b985734](https://github.com/paruff/fawkes/commit/b9857347322261b6e29898879f3f456d963e3eaf))
* **ci:** bump uFawkesPipe reusables to v1.16.0-beta.1 ([#2246](https://github.com/paruff/fawkes/issues/2246)) ([034cde1](https://github.com/paruff/fawkes/commit/034cde1fabe293799f9c571c98e0f03e3a1ba1c4))
* **deps-dev:** bump croniter from 6.2.4 to 7.0.0 ([#2338](https://github.com/paruff/fawkes/issues/2338)) ([e2406d3](https://github.com/paruff/fawkes/commit/e2406d32282c14cbdc5c06acc9458bfe4754c1a5))
* **deps-dev:** bump flake8 from 7.4.1 to 7.5.0 ([#2292](https://github.com/paruff/fawkes/issues/2292)) ([1f1c574](https://github.com/paruff/fawkes/commit/1f1c574f29f5d03b40c00b18b242a2e9d3407e43))
* **deps-dev:** bump gitpython from 3.2.0 to 3.2.1 ([#2265](https://github.com/paruff/fawkes/issues/2265)) ([81ddeb8](https://github.com/paruff/fawkes/commit/81ddeb8e80a7a6b44bb714c63fbc521eaa634c98))
* **deps-dev:** bump hypothesis from 6.168.5 to 6.169.0 ([#2259](https://github.com/paruff/fawkes/issues/2259)) ([2b1c967](https://github.com/paruff/fawkes/commit/2b1c96724ba398120ba79d2215928a0b6de4eba7))
* **deps-dev:** bump hypothesis from 6.169.1 to 6.170.2 ([#2271](https://github.com/paruff/fawkes/issues/2271)) ([86493ec](https://github.com/paruff/fawkes/commit/86493ecc9f27e25624294acad155ffa47d5801b9))
* **deps-dev:** bump ipython from 9.17.1 to 9.18.0 ([#2293](https://github.com/paruff/fawkes/issues/2293)) ([6c5b166](https://github.com/paruff/fawkes/commit/6c5b166d42ef572691698e649e6d8d4d9bc21605))
* **deps-dev:** bump kubernetes from 36.0.3 to 37.0.1 ([#2258](https://github.com/paruff/fawkes/issues/2258)) ([47249a6](https://github.com/paruff/fawkes/commit/47249a6be181f25302e82f5e0239df8be71bd733))
* **deps-dev:** bump pre-commit from 4.6.2 to 4.7.0 ([#2270](https://github.com/paruff/fawkes/issues/2270)) ([660e7d3](https://github.com/paruff/fawkes/commit/660e7d36916e78fce4938ec3804dd9d3ad0a131a))
* **deps-dev:** bump pytest from 9.1.1 to 9.2.0 ([#2294](https://github.com/paruff/fawkes/issues/2294)) ([97ccc49](https://github.com/paruff/fawkes/commit/97ccc49d27403f1c35a18491a4ff354f297d2176))
* **deps-dev:** bump pytest-asyncio from 1.4.1 to 1.4.1.post1 ([#2291](https://github.com/paruff/fawkes/issues/2291)) ([a7ab438](https://github.com/paruff/fawkes/commit/a7ab4386034e385677b0eb8d5a5184bf766a9151))
* **deps-dev:** bump ruff from 0.16.10 to 0.17.0 ([#2254](https://github.com/paruff/fawkes/issues/2254)) ([6f8be88](https://github.com/paruff/fawkes/commit/6f8be888983361a563622fce1fa22461da57e01a))
* **deps-dev:** bump the python-patch group across 1 directory with 3 updates ([#2264](https://github.com/paruff/fawkes/issues/2264)) ([498545d](https://github.com/paruff/fawkes/commit/498545d6e37f0949f7635e257a2339b0d67fbb67))
* **deps-dev:** bump the python-patch group across 1 directory with 7 updates ([#2297](https://github.com/paruff/fawkes/issues/2297)) ([8d13acc](https://github.com/paruff/fawkes/commit/8d13accfdfc053ced9117fb70db3468ca123716f))
* **deps-dev:** bump the python-patch group with 2 updates ([#2268](https://github.com/paruff/fawkes/issues/2268)) ([76c22a1](https://github.com/paruff/fawkes/commit/76c22a1de53141624fe842db4755192890e08e39))
* **deps-dev:** bump the python-patch group with 3 updates ([#2242](https://github.com/paruff/fawkes/issues/2242)) ([db18e55](https://github.com/paruff/fawkes/commit/db18e556f9f181e869dfc44f11d2a6dcc7a78d3e))
* **deps-dev:** bump the python-patch group with 4 updates ([#2283](https://github.com/paruff/fawkes/issues/2283)) ([f3d6f8d](https://github.com/paruff/fawkes/commit/f3d6f8d08944ca2b368b059afe4444cd75d6e522))
* **deps-dev:** bump vite ([#2263](https://github.com/paruff/fawkes/issues/2263)) ([decf751](https://github.com/paruff/fawkes/commit/decf751dd404696a635db459d69297455721d8cd))
* **deps-dev:** bump weaviate-client from 4.23.1 to 4.24.0 ([#2285](https://github.com/paruff/fawkes/issues/2285)) ([90b587a](https://github.com/paruff/fawkes/commit/90b587a35d279a8e07b1d4397db1569eeda3a5dc))
* **deps:** bump actions/setup-node from 7.0.0 to 7.1.0 ([#2262](https://github.com/paruff/fawkes/issues/2262)) ([680615d](https://github.com/paruff/fawkes/commit/680615d0f40e52983374b0d60cc5cd3216bf8997))
* **deps:** bump actions/setup-python from 7.0.0 to 7.1.0 ([#2289](https://github.com/paruff/fawkes/issues/2289)) ([fbe2c08](https://github.com/paruff/fawkes/commit/fbe2c08a82921c88f1dfe350ad2ddc128942c330))
* **deps:** bump anomalyco/opencode/github ([#2272](https://github.com/paruff/fawkes/issues/2272)) ([033a0b5](https://github.com/paruff/fawkes/commit/033a0b51494e04e2533d865cb8875b575be023af))
* **deps:** bump anomalyco/opencode/github from 2.0.32 to 2.1.4 ([#2288](https://github.com/paruff/fawkes/issues/2288)) ([b011a4e](https://github.com/paruff/fawkes/commit/b011a4e21731d9e531c5c8ea1348e759dba2f139))
* **deps:** bump anomalyco/opencode/github from 2.1.4 to 2.2.5 ([#2295](https://github.com/paruff/fawkes/issues/2295)) ([65f4a40](https://github.com/paruff/fawkes/commit/65f4a40a693a483055ac5448bc4c8aa2361c351a))
* **deps:** bump anomalyco/opencode/github from 2.2.6 to 2.3.0 ([#2348](https://github.com/paruff/fawkes/issues/2348)) ([9363d63](https://github.com/paruff/fawkes/commit/9363d63fdfde68eba277395c3545a28cc12d3207))
* **deps:** bump azure/setup-helm from 5.0.1 to 5.1.0 ([#2347](https://github.com/paruff/fawkes/issues/2347)) ([ad40bc9](https://github.com/paruff/fawkes/commit/ad40bc9428aecc64da61a3983b058a553e5166eb))
* **deps:** bump azure/setup-kubectl from 5.1.0 to 5.2.0 ([#2244](https://github.com/paruff/fawkes/issues/2244)) ([48f8c50](https://github.com/paruff/fawkes/commit/48f8c50e7966964085c2a8cf98a91cf4625a6946))
* **deps:** bump docker/login-action from 4.6.0 to 4.7.0 ([#2287](https://github.com/paruff/fawkes/issues/2287)) ([b4b3750](https://github.com/paruff/fawkes/commit/b4b3750e5cdfc6d8b98b69867e7d43335d1841f7))
* **deps:** bump docker/login-action from 4.7.0 to 4.8.0 ([#2341](https://github.com/paruff/fawkes/issues/2341)) ([1b9ad89](https://github.com/paruff/fawkes/commit/1b9ad89f9b2dbf2ce4077810941a6c0e2cac136f))
* **deps:** bump EnricoMi/publish-unit-test-result-action ([#2261](https://github.com/paruff/fawkes/issues/2261)) ([6324613](https://github.com/paruff/fawkes/commit/63246130efc292df1786d04dfa223a4fb2fcc092))
* **deps:** bump EnricoMi/publish-unit-test-result-action ([#2340](https://github.com/paruff/fawkes/issues/2340)) ([86f7ca0](https://github.com/paruff/fawkes/commit/86f7ca0ad8a85fa6ff0a249a75f3b4a34c824313))
* **deps:** bump github/codeql-action/upload-sarif ([#2274](https://github.com/paruff/fawkes/issues/2274)) ([54f8c7a](https://github.com/paruff/fawkes/commit/54f8c7abfe8f2a90069467b033f1e55f5633a85a))
* **deps:** bump github/codeql-action/upload-sarif ([#2286](https://github.com/paruff/fawkes/issues/2286)) ([0d2021d](https://github.com/paruff/fawkes/commit/0d2021d70400308391cf6bc69bb61be78ae1a6da))
* **deps:** bump hashicorp/aws from 6.67.0 to 6.68.0 in /infra/aws ([#2257](https://github.com/paruff/fawkes/issues/2257)) ([af6dd88](https://github.com/paruff/fawkes/commit/af6dd883853e494db32ecba8fb628d11e4a2b1f4))
* **deps:** bump hashicorp/aws from 6.69.1 to 6.70.0 in /infra/aws ([#2282](https://github.com/paruff/fawkes/issues/2282)) ([4da6452](https://github.com/paruff/fawkes/commit/4da645250f4455eb4f788a39c470e6d33b5d6e7b))
* **deps:** bump hashicorp/aws from 6.71.0 to 6.72.0 in /infra/aws ([#2335](https://github.com/paruff/fawkes/issues/2335)) ([48ee6bd](https://github.com/paruff/fawkes/commit/48ee6bd3692aed6fc33551d91357d271d57b4b21))
* **deps:** bump hashicorp/azurerm from 5.8.0 to 5.9.0 in /infra/azure ([#2253](https://github.com/paruff/fawkes/issues/2253)) ([64183c6](https://github.com/paruff/fawkes/commit/64183c6c9ed174a24d554f54f876705ead04d05a))
* **deps:** bump hashicorp/azurerm in /infra/azure ([#2281](https://github.com/paruff/fawkes/issues/2281)) ([55d7f99](https://github.com/paruff/fawkes/commit/55d7f994b38c1341164f401b48d4c56fc0e6e5cb))
* **deps:** bump hashicorp/azurerm in /infra/azure ([#2334](https://github.com/paruff/fawkes/issues/2334)) ([36eb373](https://github.com/paruff/fawkes/commit/36eb373ea9161ce290f09c49365224b63bfa6bd0))
* **deps:** bump hashicorp/http from 3.6.2 to 3.6.3 in /infra/azure ([#2279](https://github.com/paruff/fawkes/issues/2279)) ([0285579](https://github.com/paruff/fawkes/commit/0285579fa552ffdb4fdc60c803a4d7a8dfb2e102))
* **deps:** bump hashicorp/kubernetes from 3.3.0 to 3.4.0 in /infra/aws ([#2280](https://github.com/paruff/fawkes/issues/2280)) ([f0b8755](https://github.com/paruff/fawkes/commit/f0b8755c245f47a21a93f2661306151a8d37da9a))
* **deps:** bump hashicorp/kubernetes from 3.4.0 to 3.5.0 in /infra/aws ([#2333](https://github.com/paruff/fawkes/issues/2333)) ([d129020](https://github.com/paruff/fawkes/commit/d1290208a6d1691308f900dd8ee8ff46b48c30a4))
* **deps:** bump infracost/actions/setup from 4.2.0 to 5.0.1 ([#2273](https://github.com/paruff/fawkes/issues/2273)) ([c717984](https://github.com/paruff/fawkes/commit/c717984b838df52774bf17a29f32d20413241751))
* **deps:** bump mkdocs-material from 9.7.7 to 9.8.0 ([#2284](https://github.com/paruff/fawkes/issues/2284)) ([769bcaf](https://github.com/paruff/fawkes/commit/769bcaf71699cab7e8522f4133b129e4298f85f5))
* **deps:** bump py-cov-action/python-coverage-comment-action ([#2349](https://github.com/paruff/fawkes/issues/2349)) ([53ce86d](https://github.com/paruff/fawkes/commit/53ce86d105e39a0dd313854c92d53af4edd4b9e9))
* **deps:** bump pymdown-extensions from 12.1 to 12.2 ([#2256](https://github.com/paruff/fawkes/issues/2256)) ([8a57f62](https://github.com/paruff/fawkes/commit/8a57f624820e0a9a6cf0669fc8a1540517adb17e))
* **deps:** bump pymdown-extensions from 12.2 to 12.3 ([#2269](https://github.com/paruff/fawkes/issues/2269)) ([c51e506](https://github.com/paruff/fawkes/commit/c51e506da4d7026d1a5e54a106027d943e4a647a))
* **deps:** bump pymdown-extensions from 12.3 to 13.0 ([#2337](https://github.com/paruff/fawkes/issues/2337)) ([179dd80](https://github.com/paruff/fawkes/commit/179dd8000dadc399f982491b156af742e0198e65))
* **deps:** bump python in /services/mcp-k8s-server ([#2278](https://github.com/paruff/fawkes/issues/2278)) ([13fac8f](https://github.com/paruff/fawkes/commit/13fac8fea30450536c3a087bf1e534d065f4a060))
* **deps:** bump python in /services/mcp-k8s-server ([#2332](https://github.com/paruff/fawkes/issues/2332)) ([2ba87d6](https://github.com/paruff/fawkes/commit/2ba87d6e564a005bc3fe49f9e1659f997ea3f9ba))
* **deps:** bump the github-actions-patch group with 2 updates ([#2243](https://github.com/paruff/fawkes/issues/2243)) ([e5ab71f](https://github.com/paruff/fawkes/commit/e5ab71f22c8a6ada46e04c32eb1c8a6e6870ad94))
* **deps:** bump the github-actions-patch group with 4 updates ([#2260](https://github.com/paruff/fawkes/issues/2260)) ([1148854](https://github.com/paruff/fawkes/commit/11488545478db37f93af40c2c3044d6f04568530))
* **deps:** bump the github-actions-patch group with 4 updates ([#2339](https://github.com/paruff/fawkes/issues/2339)) ([b5f25bc](https://github.com/paruff/fawkes/commit/b5f25bc6eafae310134ee75254ba27d3a7369d5d))
* **deps:** bump the go_modules group across 1 directory with 2 updates ([#2275](https://github.com/paruff/fawkes/issues/2275)) ([31e0d41](https://github.com/paruff/fawkes/commit/31e0d41dd551387e859b017a1b8539fa1e03c7aa))
* **deps:** bump the go_modules group across 1 directory with 4 updates ([#2309](https://github.com/paruff/fawkes/issues/2309)) ([f9dec65](https://github.com/paruff/fawkes/commit/f9dec65f04f345a698bae44f9f707364d4fe42c0))
* **deps:** bump the npm_and_yarn group across 1 directory with 6 updates ([#2276](https://github.com/paruff/fawkes/issues/2276)) ([add8ac6](https://github.com/paruff/fawkes/commit/add8ac60c8b33d9369112d258cfe8889c7a66391))
* **deps:** bump the pip group across 8 directories with 2 updates ([#2308](https://github.com/paruff/fawkes/issues/2308)) ([563149f](https://github.com/paruff/fawkes/commit/563149f9e9321226208ff1fe457d4ca976e00e9a))
* **deps:** bump the python-patch group across 1 directory with 5 updates ([#2346](https://github.com/paruff/fawkes/issues/2346)) ([39dc01d](https://github.com/paruff/fawkes/commit/39dc01d1f9b266902adeffa77d8c2d1c66c3733a))
* **infra:** adopt the OpenCode shift-left plugin ([#153](https://github.com/paruff/fawkes/issues/153)) ([#2245](https://github.com/paruff/fawkes/issues/2245)) ([8fc9af8](https://github.com/paruff/fawkes/commit/8fc9af821a7b450ff061220052a64692cc0faf8e))
* **infra:** make validate the hook gate, move cluster check ([#2306](https://github.com/paruff/fawkes/issues/2306)) ([#2342](https://github.com/paruff/fawkes/issues/2342)) ([af86cea](https://github.com/paruff/fawkes/commit/af86cea35defee58f128d7435c5d7f580d06ecff))
* **lint:** ignore UP017 and FURB162, new in ruff 0.17.3 ([#2297](https://github.com/paruff/fawkes/issues/2297)) ([#2324](https://github.com/paruff/fawkes/issues/2324)) ([368206d](https://github.com/paruff/fawkes/commit/368206d7f0146a02ad5fb4cd5d4108d831232ae2))
* **templates:** drop dangling label references from issue templates ([#2237](https://github.com/paruff/fawkes/issues/2237)) ([7ae1593](https://github.com/paruff/fawkes/commit/7ae15936c9e4d57f91dd658d2136780bbeb40491))

## [0.3.163](https://github.com/paruff/fawkes/compare/v0.3.162...v0.3.163) (2026-10-07)


### Added

* **ci:** adopt uFawkesPipe's shared shift-left hooks ([#2223](https://github.com/paruff/fawkes/issues/2223)) ([b9c3ca7](https://github.com/paruff/fawkes/commit/b9c3ca783cadb2158d4adbbb348cb42ae97c3095))


### Chores

* **infra:** keep one CODEOWNERS, at .github/CODEOWNERS ([#2225](https://github.com/paruff/fawkes/issues/2225)) ([34e7324](https://github.com/paruff/fawkes/commit/34e73241b7b8e4aeb65c8506d58e1697263fc5a5))

## [0.3.162](https://github.com/paruff/fawkes/compare/v0.3.161...v0.3.162) (2026-10-06)


### Fixed

* **ci:** pin actions, drop secrets inherit, fix workflow lint findings ([#2219](https://github.com/paruff/fawkes/issues/2219)) ([fc56798](https://github.com/paruff/fawkes/commit/fc5679831f6e0409ffe6cf183710714a8fef33f5))


### Chores

* **deps:** bump the npm_and_yarn group across 1 directory with 3 updates ([#2217](https://github.com/paruff/fawkes/issues/2217)) ([e311f60](https://github.com/paruff/fawkes/commit/e311f6070d31a939463c35704bd0ef1b776c0d01))

## [0.3.161](https://github.com/paruff/fawkes/compare/v0.3.160...v0.3.161) (2026-10-06)


### Fixed

* **ci:** pass workflow inputs and secrets through env, never into scripts ([#2203](https://github.com/paruff/fawkes/issues/2203)) ([f028132](https://github.com/paruff/fawkes/commit/f0281320761784f301fb99ee57e539b74ace6bb2))


### Chores

* **deps-dev:** bump gitpython from 3.1.62 to 3.2.0 ([#2212](https://github.com/paruff/fawkes/issues/2212)) ([d0a2aae](https://github.com/paruff/fawkes/commit/d0a2aaed89545ee4451857120eefca7abc3582bc))
* **deps-dev:** bump mypy from 2.3.1 to 2.4.0 ([#2215](https://github.com/paruff/fawkes/issues/2215)) ([8c7b55b](https://github.com/paruff/fawkes/commit/8c7b55b6f1b525ba5708baf28a0e8f7bdd5578e7))
* **deps-dev:** bump pylint from 4.0.9 to 4.1.1 ([#2213](https://github.com/paruff/fawkes/issues/2213)) ([d19f378](https://github.com/paruff/fawkes/commit/d19f37833b98c82943fe7bbdc239c34b463fafa4))
* **deps-dev:** bump pytest-bdd from 8.1.0 to 9.0.0 ([#2214](https://github.com/paruff/fawkes/issues/2214)) ([3d77c99](https://github.com/paruff/fawkes/commit/3d77c99edc92f323e84375a2a22c724afb8585e6))
* **deps-dev:** bump the python-patch group with 2 updates ([#2211](https://github.com/paruff/fawkes/issues/2211)) ([3fc30a1](https://github.com/paruff/fawkes/commit/3fc30a1911ada202b2a65243201bf6d99de0817b))
* **deps:** bump hashicorp/aws from 6.66.0 to 6.67.0 in /infra/aws ([#2210](https://github.com/paruff/fawkes/issues/2210)) ([0dd6b87](https://github.com/paruff/fawkes/commit/0dd6b8739edaa80e0943e7f37b5d301b93780b27))
* **deps:** bump hashicorp/azurerm from 5.7.0 to 5.8.0 in /infra/azure ([#2209](https://github.com/paruff/fawkes/issues/2209)) ([b62e92c](https://github.com/paruff/fawkes/commit/b62e92cd361063a55a2bfbafa2561d64c51621e2))
* **deps:** bump hashicorp/kubernetes from 3.2.1 to 3.3.0 in /infra/aws ([#2208](https://github.com/paruff/fawkes/issues/2208)) ([835164c](https://github.com/paruff/fawkes/commit/835164c65f3ab5c9d0c313dac9072a876bd4e6c1))
* **deps:** bump the github-actions-patch group with 2 updates ([#2216](https://github.com/paruff/fawkes/issues/2216)) ([caccdfe](https://github.com/paruff/fawkes/commit/caccdfe587796b98ec000565d508b7faae18e772))

## [0.3.160](https://github.com/paruff/fawkes/compare/v0.3.159...v0.3.160) (2026-10-03)


### Chores

* **devcontainer:** declare hostRequirements (2 CPUs, 4 GB) ([#2201](https://github.com/paruff/fawkes/issues/2201)) ([adc9411](https://github.com/paruff/fawkes/commit/adc94115cd112a83f8a798c80efb6e631d970578))

## [0.3.159](https://github.com/paruff/fawkes/compare/v0.3.158...v0.3.159) (2026-10-03)


### Chores

* **devcontainer:** use the shared fawkes-space CDE (2.0.0-rc.1) ([#2198](https://github.com/paruff/fawkes/issues/2198)) ([9373eea](https://github.com/paruff/fawkes/commit/9373eeae447d431be6b479d260c937d7ff79dde1))

## [0.3.158](https://github.com/paruff/fawkes/compare/v0.3.157...v0.3.158) (2026-10-03)


### Fixed

* **design-system:** default primary to Indigo 600 for AA contrast ([#2195](https://github.com/paruff/fawkes/issues/2195)) ([746cfa5](https://github.com/paruff/fawkes/commit/746cfa5f11dc2be273523284eba9b0f928e7ffba))

## [0.3.157](https://github.com/paruff/fawkes/compare/v0.3.156...v0.3.157) (2026-10-03)


### Added

* **docs:** apply suite design tokens to the docs site ([#2193](https://github.com/paruff/fawkes/issues/2193)) ([704fcc2](https://github.com/paruff/fawkes/commit/704fcc26537dad31fbb71ab0934c38d5986c3ca0))


### Docs

* **design:** point to the suite design reference ([#2192](https://github.com/paruff/fawkes/issues/2192)) ([99cd932](https://github.com/paruff/fawkes/commit/99cd932d85258e7359b8d338e267d08422008d88))

## [0.3.156](https://github.com/paruff/fawkes/compare/v0.3.155...v0.3.156) (2026-10-02)


### Fixed

* **ci:** pin mcp-k8s-server back to python 3.13.14 (3.15rc has no wheels) ([#2183](https://github.com/paruff/fawkes/issues/2183)) ([34889d9](https://github.com/paruff/fawkes/commit/34889d91c821a512958623c5860d595acb342b81))


### Docs

* stop naming retired planes and Jenkins as current in the README ([#2185](https://github.com/paruff/fawkes/issues/2185)) ([318f903](https://github.com/paruff/fawkes/commit/318f903198a8792c352cc20db710af8502268450))


### Chores

* **deps-dev:** bump flake8 from 7.3.0 to 7.4.1 ([#2177](https://github.com/paruff/fawkes/issues/2177)) ([f71dbad](https://github.com/paruff/fawkes/commit/f71dbad305aa3e3d894975382a66399ea720207f))
* **deps-dev:** bump the python-patch group with 2 updates ([#2176](https://github.com/paruff/fawkes/issues/2176)) ([83119a6](https://github.com/paruff/fawkes/commit/83119a62eded52260fc5585121a984e71c135dba))
* **deps:** bump python in /services/mcp-k8s-server ([#2179](https://github.com/paruff/fawkes/issues/2179)) ([f9e5d6a](https://github.com/paruff/fawkes/commit/f9e5d6a7b2f7ec4e115291198d2099c6a0708aa7))
* **deps:** bump python in /services/mcp-k8s-server ([#2184](https://github.com/paruff/fawkes/issues/2184)) ([040b03d](https://github.com/paruff/fawkes/commit/040b03d4148e4835bfde25e39c3d3cee7bb0608c))
* **deps:** bump the github-actions-patch group with 4 updates ([#2180](https://github.com/paruff/fawkes/issues/2180)) ([ff661b1](https://github.com/paruff/fawkes/commit/ff661b1bd35cfcb28225690a5a44cf5af2d8f53a))

## [0.3.155](https://github.com/paruff/fawkes/compare/v0.3.154...v0.3.155) (2026-10-02)


### Fixed

* **agents:** repoint agents at existing skills, check skills resolve ([#2171](https://github.com/paruff/fawkes/issues/2171)) ([6dd3c5e](https://github.com/paruff/fawkes/commit/6dd3c5e466fdfccd4fd79e807451f0de3d444ce4))
* **suite:** sync 4 agents, hooks, routing; unified devcontainer ([#2169](https://github.com/paruff/fawkes/issues/2169)) ([ac334ac](https://github.com/paruff/fawkes/commit/ac334ac6b4258ec773a5fec3a1e014ef12bc0546))


### Docs

* add a root INTENT.md (pre-alpha scope, Alpha gate, graduation role) ([#2173](https://github.com/paruff/fawkes/issues/2173)) ([f3728de](https://github.com/paruff/fawkes/commit/f3728de61255d35a0333241f6834fbb6a98e15ca))


### Chores

* **deps-dev:** bump the npm_and_yarn group across 1 directory with 3 updates ([#2172](https://github.com/paruff/fawkes/issues/2172)) ([0fbb70a](https://github.com/paruff/fawkes/commit/0fbb70a35057234f005bf4580ebd68dd3788580c))

## [0.3.154](https://github.com/paruff/fawkes/compare/v0.3.153...v0.3.154) (2026-09-28)


### Chores

* **deps-dev:** bump boto3 from 1.43.97 to 1.43.102 ([#2160](https://github.com/paruff/fawkes/issues/2160)) ([f74bee9](https://github.com/paruff/fawkes/commit/f74bee940738111a4f60d01b88b72fb30d0906de))
* **deps-dev:** bump hypothesis from 6.168.0 to 6.168.1 ([#2159](https://github.com/paruff/fawkes/issues/2159)) ([81d5bd8](https://github.com/paruff/fawkes/commit/81d5bd884d9f629d0df7494e3e1275c6c5e84e3a))
* **deps-dev:** bump pylint from 4.0.8 to 4.0.9 ([#2162](https://github.com/paruff/fawkes/issues/2162)) ([da9ba2d](https://github.com/paruff/fawkes/commit/da9ba2da2f94ed504aa3b776838c306b98386a96))
* **deps-dev:** bump ruff from 0.16.8 to 0.16.9 ([#2164](https://github.com/paruff/fawkes/issues/2164)) ([cec4c69](https://github.com/paruff/fawkes/commit/cec4c695caf7329cc4b66791220d44c25d8b7b8c))
* **deps:** bump hashicorp/aws from 6.65.0 to 6.66.0 in /infra/aws ([#2161](https://github.com/paruff/fawkes/issues/2161)) ([7dc0dae](https://github.com/paruff/fawkes/commit/7dc0daeb8bda2d68053d3bfc598532698075ca9d))
* **deps:** bump hashicorp/azurerm from 5.6.0 to 5.7.0 in /infra/azure ([#2158](https://github.com/paruff/fawkes/issues/2158)) ([6b2f50f](https://github.com/paruff/fawkes/commit/6b2f50f1957200bb49a3fee8f83583f6872d1742))
* **deps:** bump py-cov-action/python-coverage-comment-action ([#2166](https://github.com/paruff/fawkes/issues/2166)) ([b7ff711](https://github.com/paruff/fawkes/commit/b7ff711cf66a292f7d46574513546ce5fc33593b))
* **deps:** bump pymdown-extensions from 12.0.1 to 12.1 ([#2163](https://github.com/paruff/fawkes/issues/2163)) ([c0171fc](https://github.com/paruff/fawkes/commit/c0171fc37fd347e94fad2a1e6c09d96a8fcb587a))
* **deps:** bump the github-actions-patch group with 5 updates ([#2165](https://github.com/paruff/fawkes/issues/2165)) ([b688958](https://github.com/paruff/fawkes/commit/b68895892a56200c9ea758cac607d1f25c00aeb6))

## [0.3.153](https://github.com/paruff/fawkes/compare/v0.3.152...v0.3.153) (2026-09-21)


### Chores

* **deps-dev:** bump boto3 from 1.43.92 to 1.43.97 ([#2148](https://github.com/paruff/fawkes/issues/2148)) ([f92fea6](https://github.com/paruff/fawkes/commit/f92fea69b3e7a38947d6248246e6308e7d3891d5))
* **deps-dev:** bump gitpython from 3.1.61 to 3.1.62 ([#2150](https://github.com/paruff/fawkes/issues/2150)) ([db9100d](https://github.com/paruff/fawkes/commit/db9100da36e0db19e9350f02d50a8efba7db6e7d))
* **deps-dev:** bump ruff from 0.16.7 to 0.16.8 ([#2151](https://github.com/paruff/fawkes/issues/2151)) ([09223f9](https://github.com/paruff/fawkes/commit/09223f924516e37bf0b69d0f7fb1d1e7bc250787))
* **deps:** bump docker/build-push-action from 7.3.0 to 7.4.0 ([#2153](https://github.com/paruff/fawkes/issues/2153)) ([3b96430](https://github.com/paruff/fawkes/commit/3b96430c6f942e11b74bd1bacbf282e596dbb1c1))
* **deps:** bump docker/setup-qemu-action from 4.3.0 to 4.4.0 ([#2154](https://github.com/paruff/fawkes/issues/2154)) ([9231efd](https://github.com/paruff/fawkes/commit/9231efd627395e58dcae6aba268f35069cb16c62))
* **deps:** bump hashicorp/aws from 6.64.0 to 6.65.0 in /infra/aws ([#2147](https://github.com/paruff/fawkes/issues/2147)) ([c61fd97](https://github.com/paruff/fawkes/commit/c61fd97460caea6fc067fe3f2edb6aaf85eb2fe1))
* **deps:** bump hashicorp/azurerm from 5.5.0 to 5.6.0 in /infra/azure ([#2145](https://github.com/paruff/fawkes/issues/2145)) ([085450b](https://github.com/paruff/fawkes/commit/085450bb38763f9d38fab29ed67699da948be1ef))
* **deps:** bump hashicorp/random from 3.9.0 to 3.9.1 in /infra/aws ([#2149](https://github.com/paruff/fawkes/issues/2149)) ([c882489](https://github.com/paruff/fawkes/commit/c8824899efa8c09fe932ff08ccb728900955f5c1))
* **deps:** bump pymdown-extensions from 11.0.2 to 12.0.1 ([#2146](https://github.com/paruff/fawkes/issues/2146)) ([4f5a378](https://github.com/paruff/fawkes/commit/4f5a378442200666dc6c5e4ae31d46a8cebda814))
* **deps:** bump the github-actions-patch group with 5 updates ([#2152](https://github.com/paruff/fawkes/issues/2152)) ([cc2e707](https://github.com/paruff/fawkes/commit/cc2e7077d8bbef96ca621fd471046dab1b900420))

## [0.3.152](https://github.com/paruff/fawkes/compare/v0.3.151...v0.3.152) (2026-09-18)


### Added

* **dora:** fawkes-on-fawkes DORA self-measurement — closes bridge-plan Phase 5 ([#2144](https://github.com/paruff/fawkes/issues/2144)) ([301a17a](https://github.com/paruff/fawkes/commit/301a17adecfc45b3396a1eee17116d0dea9190a3))


### Chores

* **azure:** disable Container Insights, enable VPA addon ([#2142](https://github.com/paruff/fawkes/issues/2142)) ([7c9a52b](https://github.com/paruff/fawkes/commit/7c9a52b4764d6768c0656712d8e0cc2b6635d87c))

## [0.3.151](https://github.com/paruff/fawkes/compare/v0.3.150...v0.3.151) (2026-09-18)


### Chores

* **deps:** bump go.opentelemetry.io/otel/sdk ([#2140](https://github.com/paruff/fawkes/issues/2140)) ([cfdc78c](https://github.com/paruff/fawkes/commit/cfdc78cd9ab77700f694b0dd9a3a83546d8174cd))

## [0.3.150](https://github.com/paruff/fawkes/compare/v0.3.149...v0.3.150) (2026-09-17)


### Fixed

* **postgresql:** break the CNPG-operator/sealed-secrets atomic-sync bundle ([#2138](https://github.com/paruff/fawkes/issues/2138)) ([e1a5994](https://github.com/paruff/fawkes/commit/e1a5994e06830957ab54565dc6b511f32531d35d))

## [0.3.149](https://github.com/paruff/fawkes/compare/v0.3.148...v0.3.149) (2026-09-17)


### Added

* **devex:** wire Backstage and SPACE metrics into the platform, live-verified on Azure ([#2136](https://github.com/paruff/fawkes/issues/2136)) ([b06abd2](https://github.com/paruff/fawkes/commit/b06abd26c169bfe0309d4c4f50da5b95109250e2))

## [0.3.148](https://github.com/paruff/fawkes/compare/v0.3.147...v0.3.148) (2026-09-17)


### Fixed

* **tekton:** live-verify shift-left security gate and canary rollback on Azure ([#2134](https://github.com/paruff/fawkes/issues/2134)) ([cbd0cb9](https://github.com/paruff/fawkes/commit/cbd0cb9a7bfa5adef4b53a6c9829e5454a2c6ea3))

## [0.3.147](https://github.com/paruff/fawkes/compare/v0.3.146...v0.3.147) (2026-09-16)


### Added

* **dora:** wire real Alertmanager-backed MTTR (missing from merged [#2129](https://github.com/paruff/fawkes/issues/2129)) ([#2132](https://github.com/paruff/fawkes/issues/2132)) ([a143c20](https://github.com/paruff/fawkes/commit/a143c207df082b5b2fea9f4b8c59561f4175074f))

## [0.3.146](https://github.com/paruff/fawkes/compare/v0.3.145...v0.3.146) (2026-09-16)


### Fixed

* **dora:** tolerate Spot taint + real DORA metrics against live-verified names ([#2129](https://github.com/paruff/fawkes/issues/2129)) ([4172e25](https://github.com/paruff/fawkes/commit/4172e250bbad6adef6ef31f1124ccb9fb2a04ea3))

## [0.3.145](https://github.com/paruff/fawkes/compare/v0.3.144...v0.3.145) (2026-09-16)


### Docs

* **planning:** sync EXECUTION_QUEUE.md and plan-for-the-day.md to today ([#2127](https://github.com/paruff/fawkes/issues/2127)) ([08f9ff0](https://github.com/paruff/fawkes/commit/08f9ff056973757d80345644ab882403c63763e8))

## [0.3.144](https://github.com/paruff/fawkes/compare/v0.3.143...v0.3.144) (2026-09-16)


### Fixed

* **azure:** write kubeconfig so ignite.sh can't silently target the wrong cluster ([#2123](https://github.com/paruff/fawkes/issues/2123)) ([056e56f](https://github.com/paruff/fawkes/commit/056e56f07280101e6c543700f309f3a0d05b8919))

## [0.3.143](https://github.com/paruff/fawkes/compare/v0.3.142...v0.3.143) (2026-09-16)


### Docs

* **milestones:** map golden-path verification planes to phase gates ([#2121](https://github.com/paruff/fawkes/issues/2121)) ([e802760](https://github.com/paruff/fawkes/commit/e80276049857478b712bda1ab8c2531f86c0627b))

## [0.3.142](https://github.com/paruff/fawkes/compare/v0.3.141...v0.3.142) (2026-09-16)


### Fixed

* **observability:** deploy DORA recording rules, correct P0/P1 status drift ([#2118](https://github.com/paruff/fawkes/issues/2118)) ([d086bf5](https://github.com/paruff/fawkes/commit/d086bf5889fe4fcbddefe3a2add5c26c2bd8170c))

## [0.3.141](https://github.com/paruff/fawkes/compare/v0.3.140...v0.3.141) (2026-09-16)


### Added

* P1 sprint items — secrets, IRSA, integration tests, design specs ([#2114](https://github.com/paruff/fawkes/issues/2114)) ([d45e562](https://github.com/paruff/fawkes/commit/d45e56239b0b29f65ee6901e4c8cd2fccdd05deb))

## [0.3.140](https://github.com/paruff/fawkes/compare/v0.3.139...v0.3.140) (2026-09-15)


### Added

* clear P0 release gate items ([#2112](https://github.com/paruff/fawkes/issues/2112)) ([330896c](https://github.com/paruff/fawkes/commit/330896cd12079b4ab9f7a26b7676d79fa36aec27))

## [0.3.139](https://github.com/paruff/fawkes/compare/v0.3.138...v0.3.139) (2026-09-14)


### Chores

* **deps-dev:** bump weaviate-client from 4.23.0 to 4.23.1 ([#2099](https://github.com/paruff/fawkes/issues/2099)) ([d2e31c3](https://github.com/paruff/fawkes/commit/d2e31c3deec332e1d81fc002370bb9e651c02724))
* **deps:** bump actions/checkout from 4 to 7 ([#2105](https://github.com/paruff/fawkes/issues/2105)) ([ed3f39e](https://github.com/paruff/fawkes/commit/ed3f39e3bf085ad38228c92a8e760dd04ecb5fa8))
* **deps:** bump actions/github-script ([#2109](https://github.com/paruff/fawkes/issues/2109)) ([25ce315](https://github.com/paruff/fawkes/commit/25ce31521fb123b04903bfce9f25d87f802e45b8))
* **deps:** bump github/codeql-action/analyze ([#2106](https://github.com/paruff/fawkes/issues/2106)) ([5d9d2fe](https://github.com/paruff/fawkes/commit/5d9d2fefc0f3b23d46bb90514da40a64da280700))
* **deps:** bump github/codeql-action/upload-sarif ([#2108](https://github.com/paruff/fawkes/issues/2108)) ([ba3c040](https://github.com/paruff/fawkes/commit/ba3c040619fa2c31935660e3f18495f848a3cf34))

## [0.3.138](https://github.com/paruff/fawkes/compare/v0.3.137...v0.3.138) (2026-09-14)


### Chores

* **deps-dev:** bump boto3 from 1.43.89 to 1.43.92 ([#2098](https://github.com/paruff/fawkes/issues/2098)) ([32f2d28](https://github.com/paruff/fawkes/commit/32f2d283332339a8032236fe24b2411a8813fde1))
* **deps-dev:** bump croniter from 2.0.1 to 6.2.4 ([#2095](https://github.com/paruff/fawkes/issues/2095)) ([1ab8859](https://github.com/paruff/fawkes/commit/1ab8859100b9b67ba102cf75c3b9533ca8a21630))
* **deps-dev:** bump hypothesis from 6.165.10 to 6.168.0 ([#2094](https://github.com/paruff/fawkes/issues/2094)) ([745e383](https://github.com/paruff/fawkes/commit/745e3832e7c7c11f2c38a4f168d3e439a7be57f4))
* **deps-dev:** bump ruff from 0.16.6 to 0.16.7 ([#2096](https://github.com/paruff/fawkes/issues/2096)) ([c6488f6](https://github.com/paruff/fawkes/commit/c6488f681dd1229599487fa30eac9b73e8c7ca79))
* **deps:** bump actions/cache from 4.3.0 to 6.1.0 ([#2100](https://github.com/paruff/fawkes/issues/2100)) ([001899b](https://github.com/paruff/fawkes/commit/001899bdc88c202f4db8dc65638a4792f03045fa))
* **deps:** bump actions/upload-artifact from 4 to 7 ([#2101](https://github.com/paruff/fawkes/issues/2101)) ([a0fec9c](https://github.com/paruff/fawkes/commit/a0fec9c6b4c965d8b8eac122eb87301b359693d3))
* **deps:** bump anomalyco/opencode/github from 1.18.30 to 2.0.0 ([#2103](https://github.com/paruff/fawkes/issues/2103)) ([ee4f87e](https://github.com/paruff/fawkes/commit/ee4f87e4910baead61489bb77be6c58916afdb5b))
* **deps:** bump azure/login from 3.0.2 to 3.1.0 ([#2104](https://github.com/paruff/fawkes/issues/2104)) ([e5c517c](https://github.com/paruff/fawkes/commit/e5c517c35b170a1888ec645f334679872100db3e))
* **deps:** bump github/codeql-action/autobuild ([#2102](https://github.com/paruff/fawkes/issues/2102)) ([e6c2ba5](https://github.com/paruff/fawkes/commit/e6c2ba5113df871cff9cd7f48ca9fded5ae8f24a))
* **deps:** bump hashicorp/aws from 6.63.0 to 6.64.0 in /infra/aws ([#2097](https://github.com/paruff/fawkes/issues/2097)) ([9b54d06](https://github.com/paruff/fawkes/commit/9b54d0670d49de1bf342d09e4e52a5833b6c1096))
* **deps:** bump hashicorp/azurerm from 5.4.0 to 5.5.0 in /infra/azure ([#2093](https://github.com/paruff/fawkes/issues/2093)) ([a555262](https://github.com/paruff/fawkes/commit/a5552620837b62f2c2950e37b38db2a6f3cb8a7c))

## [0.3.137](https://github.com/paruff/fawkes/compare/v0.3.136...v0.3.137) (2026-09-14)


### Added

* **arch:** integrate architect feedback — Tekton, 2 monoliths, OpenBao, native DORA ([#2091](https://github.com/paruff/fawkes/issues/2091)) ([1677efb](https://github.com/paruff/fawkes/commit/1677efb15e559768c17e0781cebdcccf4003d776))

## [0.3.136](https://github.com/paruff/fawkes/compare/v0.3.135...v0.3.136) (2026-09-13)


### Docs

* **phase2:** update Phase 0 status - merged, plan-verified, apply blocked ([#2089](https://github.com/paruff/fawkes/issues/2089)) ([b35ce1c](https://github.com/paruff/fawkes/commit/b35ce1c1768c1f1880eefb95b700fb75f200c8d3))

## [0.3.135](https://github.com/paruff/fawkes/compare/v0.3.134...v0.3.135) (2026-09-13)


### Fixed

* **argocd:** raise repo-server liveness timeout from 1s to 10s ([#2087](https://github.com/paruff/fawkes/issues/2087)) ([a127f7b](https://github.com/paruff/fawkes/commit/a127f7b47f6a9f28a5454e6894f1da2dfa5b3f85))

## [0.3.134](https://github.com/paruff/fawkes/compare/v0.3.133...v0.3.134) (2026-09-13)


### Docs

* **planning:** add 4-tier planning cascade + product discovery docs ([#2085](https://github.com/paruff/fawkes/issues/2085)) ([c03f4bd](https://github.com/paruff/fawkes/commit/c03f4bd1cd8f008759b397c84c7a17c44561c603))

## [0.3.133](https://github.com/paruff/fawkes/compare/v0.3.132...v0.3.133) (2026-09-12)


### Docs

* **phase4:** link new Alertmanager-DevLake adapter issue ([#2079](https://github.com/paruff/fawkes/issues/2079)) ([#2080](https://github.com/paruff/fawkes/issues/2080)) ([02bbb76](https://github.com/paruff/fawkes/commit/02bbb762c7594cd5d3f103b124708a231733062e))

## [0.3.132](https://github.com/paruff/fawkes/compare/v0.3.131...v0.3.132) (2026-09-12)


### Docs

* **phase3:** resolve devlake-lake blocker, document bootstrap gap ([#2078](https://github.com/paruff/fawkes/issues/2078)) ([f3b5252](https://github.com/paruff/fawkes/commit/f3b52529ee418003356e9a525bfbc3b56f6637a6))
* **plan:** update acceptance checklist with evidence links ([#2082](https://github.com/paruff/fawkes/issues/2082)) ([19296ec](https://github.com/paruff/fawkes/commit/19296ec1c988790259baefb768a79d208f96ce0b))

## [0.3.131](https://github.com/paruff/fawkes/compare/v0.3.130...v0.3.131) (2026-09-12)


### Fixed

* **azure:** add untainted user node pool so ArgoCD can schedule on AKS ([#2073](https://github.com/paruff/fawkes/issues/2073)) ([3992858](https://github.com/paruff/fawkes/commit/3992858b569183cee739a2d288369cc654d09686))

## [0.3.130](https://github.com/paruff/fawkes/compare/v0.3.129...v0.3.130) (2026-09-12)


### Docs

* **backlog:** remove 15 stale closed-issue entries, flag verification gap ([#2075](https://github.com/paruff/fawkes/issues/2075)) ([986f83e](https://github.com/paruff/fawkes/commit/986f83e2dc454624f517290e3ea274b3ecae28a1))
* **process:** add Phase 4 phase-gate rule and epic complexity-table requirement ([#2074](https://github.com/paruff/fawkes/issues/2074)) ([8f43d71](https://github.com/paruff/fawkes/commit/8f43d712467bf96b2e552571831dc348f223a885))

## [0.3.129](https://github.com/paruff/fawkes/compare/v0.3.128...v0.3.129) (2026-09-12)


### Fixed

* **prometheus:** lower server CPU/memory request to fit node capacity ([#2071](https://github.com/paruff/fawkes/issues/2071)) ([32bd93c](https://github.com/paruff/fawkes/commit/32bd93c7670d7f4d3eef910ad9eb9da508ed17ad))

## [0.3.128](https://github.com/paruff/fawkes/compare/v0.3.127...v0.3.128) (2026-09-12)


### Fixed

* **prometheus:** also disable operator's own TLS to unblock stuck pod ([#2068](https://github.com/paruff/fawkes/issues/2068)) ([7286546](https://github.com/paruff/fawkes/commit/72865468c0096fea3997245abdbc54c226657111))


### Docs

* **architecture:** document canonical cluster topology decision ([#2070](https://github.com/paruff/fawkes/issues/2070)) ([8c39e55](https://github.com/paruff/fawkes/commit/8c39e552895146a8db2e8ba1b214816a4653d48f))

## [0.3.127](https://github.com/paruff/fawkes/compare/v0.3.126...v0.3.127) (2026-09-12)


### Fixed

* **rollouts:** correct AnalysisTemplate's Prometheus service address ([#2066](https://github.com/paruff/fawkes/issues/2066)) ([5534768](https://github.com/paruff/fawkes/commit/55347687bc314462e91c7fb1915999626862a2bb))

## [0.3.126](https://github.com/paruff/fawkes/compare/v0.3.125...v0.3.126) (2026-09-12)


### Fixed

* **argocd:** wire python-fawkes-path AnalysisTemplate into a live Application ([#2064](https://github.com/paruff/fawkes/issues/2064)) ([208a2ec](https://github.com/paruff/fawkes/commit/208a2ec1376cdfcc9b1cca3b0b879831b162fab0))

## [0.3.125](https://github.com/paruff/fawkes/compare/v0.3.124...v0.3.125) (2026-09-12)


### Fixed

* **tekton:** use computeResources, not resources, for Task step limits ([#2062](https://github.com/paruff/fawkes/issues/2062)) ([2f93563](https://github.com/paruff/fawkes/commit/2f93563628b9506916ec41377d6a4cd8344bf3a3))

## [0.3.124](https://github.com/paruff/fawkes/compare/v0.3.123...v0.3.124) (2026-09-12)


### Added

* **verification-culture:** wire golden-path scripts into automated verification ([#2060](https://github.com/paruff/fawkes/issues/2060)) ([1f01ac0](https://github.com/paruff/fawkes/commit/1f01ac06d7395e4512e9709cfe5aa1e35dc4dc21))


### Docs

* **backlog:** update Phase 1/2 status to reflect actual merged work ([#2058](https://github.com/paruff/fawkes/issues/2058)) ([420bfe8](https://github.com/paruff/fawkes/commit/420bfe8403f5b3258ecfd164607d2d42b317aed1))
* save Phase 2 closure and elite-engineering-bridge plans ([#2059](https://github.com/paruff/fawkes/issues/2059)) ([92ab0d9](https://github.com/paruff/fawkes/commit/92ab0d9e5a08a3610e2c34f01f94dd817212b3ad))

## [0.3.123](https://github.com/paruff/fawkes/compare/v0.3.122...v0.3.123) (2026-09-12)


### Fixed

* **ci:** sanitize slash in image-name for reusable-sbom-generation.yml ([#2056](https://github.com/paruff/fawkes/issues/2056)) ([34862eb](https://github.com/paruff/fawkes/commit/34862eb56af3bc2d857ac4c9b32b19d6f789ec00))

## [0.3.122](https://github.com/paruff/fawkes/compare/v0.3.121...v0.3.122) (2026-09-12)


### Changed

* **golden-path:** rename tracer-bullet to python-fawkes-path ([#2054](https://github.com/paruff/fawkes/issues/2054)) ([b77f545](https://github.com/paruff/fawkes/commit/b77f5452e81b0c1ea4e6631291e66fd12ebfd8ed))

## [0.3.121](https://github.com/paruff/fawkes/compare/v0.3.120...v0.3.121) (2026-09-12)


### Fixed

* **argocd:** wire argo-rollouts and chaos-mesh into the platform ApplicationSet ([#2049](https://github.com/paruff/fawkes/issues/2049)) ([2001f63](https://github.com/paruff/fawkes/commit/2001f63ec293758495668f35525dfc8baf4b3981))

## [0.3.120](https://github.com/paruff/fawkes/compare/v0.3.119...v0.3.120) (2026-09-12)


### Fixed

* **argocd:** wire tekton-application.yaml into path-based-applications ([#2051](https://github.com/paruff/fawkes/issues/2051)) ([c0b4b7a](https://github.com/paruff/fawkes/commit/c0b4b7aaace894046fc4e2c391362b4022d2f73d))

## [0.3.119](https://github.com/paruff/fawkes/compare/v0.3.118...v0.3.119) (2026-09-12)


### Added

* **tekton:** add OWASP ZAP baseline scan task for shift-left DAST ([#2048](https://github.com/paruff/fawkes/issues/2048)) ([fdf8632](https://github.com/paruff/fawkes/commit/fdf863263f4601bd7b45e1a08e27d4da66453d4a)), closes [#2046](https://github.com/paruff/fawkes/issues/2046)

## [0.3.118](https://github.com/paruff/fawkes/compare/v0.3.117...v0.3.118) (2026-09-12)


### Fixed

* **argo-rollouts:** correct tracer-bullet AnalysisTemplate's PromQL query ([#2045](https://github.com/paruff/fawkes/issues/2045)) ([e5c078b](https://github.com/paruff/fawkes/commit/e5c078b12f825fc60b76bca36eb195166b0a4075))

## [0.3.117](https://github.com/paruff/fawkes/compare/v0.3.116...v0.3.117) (2026-09-12)


### Added

* **alertmanager:** add DevLake receiver on crash-loop alert for CFR ([#2042](https://github.com/paruff/fawkes/issues/2042)) ([8c17ea1](https://github.com/paruff/fawkes/commit/8c17ea1e522ee906b0b86fd926f91fc6443f539a)), closes [#1945](https://github.com/paruff/fawkes/issues/1945)


### Docs

* **dora:** design deployment/incident webhook schema for Change Failure Rate ([#2040](https://github.com/paruff/fawkes/issues/2040)) ([e4d197b](https://github.com/paruff/fawkes/commit/e4d197b4aa70301072a74f1741c90c5cc70bd178)), closes [#1944](https://github.com/paruff/fawkes/issues/1944)


### Chores

* **main:** release 0.3.116 ([#2041](https://github.com/paruff/fawkes/issues/2041)) ([55a0171](https://github.com/paruff/fawkes/commit/55a01711f99f5432c0d95f720b6a0c45ff9ee5f4))

## [0.3.116](https://github.com/paruff/fawkes/compare/v0.3.115...v0.3.116) (2026-09-12)


### Added

* **chaos-mesh:** add Chaos Mesh controller ArgoCD Application ([#2037](https://github.com/paruff/fawkes/issues/2037)) ([9a5d039](https://github.com/paruff/fawkes/commit/9a5d039fb76ad8550e5e93f569110912cee8f96e)), closes [#1939](https://github.com/paruff/fawkes/issues/1939)
* **chaos-mesh:** add tracer-bullet pod-kill and network-delay experiments ([#2038](https://github.com/paruff/fawkes/issues/2038)) ([a9dda9e](https://github.com/paruff/fawkes/commit/a9dda9e1f6496f16e8e4829f3168102c6091e4be)), closes [#1940](https://github.com/paruff/fawkes/issues/1940) [#1941](https://github.com/paruff/fawkes/issues/1941)

## [0.3.115](https://github.com/paruff/fawkes/compare/v0.3.114...v0.3.115) (2026-09-12)


### Added

* **tekton:** add ephemeral per-PR preview environment task ([#2035](https://github.com/paruff/fawkes/issues/2035)) ([5c7d160](https://github.com/paruff/fawkes/commit/5c7d1609c9d08bbe830c30a55fdb2f3da4355b3d))

## [0.3.114](https://github.com/paruff/fawkes/compare/v0.3.113...v0.3.114) (2026-09-12)


### Fixed

* **tekton:** re-enable sonar.qualitygate.wait now that KL-10 is fixed ([#2033](https://github.com/paruff/fawkes/issues/2033)) ([ed8674d](https://github.com/paruff/fawkes/commit/ed8674d7cfea2b14ab791c34421fadd47f43492d)), closes [#1934](https://github.com/paruff/fawkes/issues/1934)

## [0.3.113](https://github.com/paruff/fawkes/compare/v0.3.112...v0.3.113) (2026-09-12)


### Fixed

* **azure:** add explicit zone pinning for system/spot node pools ([#2029](https://github.com/paruff/fawkes/issues/2029)) ([cc3b2ac](https://github.com/paruff/fawkes/commit/cc3b2acc3c537dcad7cbb7d39a102f6d4034ffb7))

## [0.3.112](https://github.com/paruff/fawkes/compare/v0.3.111...v0.3.112) (2026-09-12)


### Added

* **azure:** add optional Spot-priced user node pool to AKS module ([#2027](https://github.com/paruff/fawkes/issues/2027)) ([69a1ba2](https://github.com/paruff/fawkes/commit/69a1ba2cbb82bc3a3466e11dfb5c07b4a4a070d3))

## [0.3.111](https://github.com/paruff/fawkes/compare/v0.3.110...v0.3.111) (2026-09-12)


### Fixed

* **prometheus:** disable admission webhook to unblock stuck sync ([#2025](https://github.com/paruff/fawkes/issues/2025)) ([fd3074b](https://github.com/paruff/fawkes/commit/fd3074b79bbba3b701980324f4214d75185abcbc))

## [0.3.110](https://github.com/paruff/fawkes/compare/v0.3.109...v0.3.110) (2026-09-12)


### Added

* **observability:** import DORA dashboards from uFawkesObs for [#1572](https://github.com/paruff/fawkes/issues/1572) ([#2023](https://github.com/paruff/fawkes/issues/2023)) ([9956b58](https://github.com/paruff/fawkes/commit/9956b58e65698ba126f1cf5e431a43f9871efdf3))

## [0.3.109](https://github.com/paruff/fawkes/compare/v0.3.108...v0.3.109) (2026-09-12)


### Fixed

* **argocd:** make repo-server/controller concurrency limits permanent ([#1959](https://github.com/paruff/fawkes/issues/1959)) ([#2021](https://github.com/paruff/fawkes/issues/2021)) ([6be9b41](https://github.com/paruff/fawkes/commit/6be9b416c84c1c457f1282137f7cc2986e960c20))

## [0.3.108](https://github.com/paruff/fawkes/compare/v0.3.107...v0.3.108) (2026-09-12)


### Fixed

* **gitops:** remove is-default-class from azure-disk-premium StorageClass ([#2018](https://github.com/paruff/fawkes/issues/2018)) ([5378404](https://github.com/paruff/fawkes/commit/5378404d1481a705ce94efa618f0c87ee120f8aa))


### Chores

* **main:** release 0.3.107 ([#2017](https://github.com/paruff/fawkes/issues/2017)) ([5637208](https://github.com/paruff/fawkes/commit/5637208f04e17dc724a704a1d27b6d74a781a897))

## [0.3.107](https://github.com/paruff/fawkes/compare/v0.3.106...v0.3.107) (2026-09-12)


### Fixed

* **gitops:** make storage-classes and loki portable off AKS ([#2015](https://github.com/paruff/fawkes/issues/2015)) ([3b078db](https://github.com/paruff/fawkes/commit/3b078dbb5d7cec09dffac2d4279eb669b1148591))
* **scripts:** correct hardcoded resource names in AT-E1-006 validator ([#2014](https://github.com/paruff/fawkes/issues/2014)) ([e78f878](https://github.com/paruff/fawkes/commit/e78f8784c433a274969bffc5efd78047c49eb4f6))

## [0.3.106](https://github.com/paruff/fawkes/compare/v0.3.105...v0.3.106) (2026-09-12)


### Fixed

* **gitops:** register path-based-applications.yaml in bootstrap kustomization ([#2012](https://github.com/paruff/fawkes/issues/2012)) ([03a3336](https://github.com/paruff/fawkes/commit/03a33363a8f61628be1f962a56b6825419bbfd58))

## [0.3.105](https://github.com/paruff/fawkes/compare/v0.3.104...v0.3.105) (2026-09-12)


### Fixed

* **ci:** enforce coverage gate and fix AT-E1 acceptance validator bugs ([#2009](https://github.com/paruff/fawkes/issues/2009)) ([e41733d](https://github.com/paruff/fawkes/commit/e41733dee0467bacd211dd23c5adf7adc6d81705))
* **gitops:** split path-based apps out of platform-applications ApplicationSet ([#2010](https://github.com/paruff/fawkes/issues/2010)) ([a47a557](https://github.com/paruff/fawkes/commit/a47a557c5e076ef25adc720cbbdf093741dd5e23))

## [0.3.104](https://github.com/paruff/fawkes/compare/v0.3.103...v0.3.104) (2026-09-12)


### Fixed

* **deps:** bump google.golang.org/grpc to v1.83.2 ([#2007](https://github.com/paruff/fawkes/issues/2007)) ([7c62945](https://github.com/paruff/fawkes/commit/7c62945b1847af9431096da13f526758a1350783))

## [0.3.103](https://github.com/paruff/fawkes/compare/v0.3.102...v0.3.103) (2026-09-12)


### Fixed

* **networking:** replace invalid letsencrypt email ([#2002](https://github.com/paruff/fawkes/issues/2002)) ([1e58870](https://github.com/paruff/fawkes/commit/1e58870c0c3c4334c4f4a40756794f5f3a4c9468))

## [0.3.102](https://github.com/paruff/fawkes/compare/v0.3.101...v0.3.102) (2026-09-12)


### Docs

* rewrite BACKLOG.md as integrated IDP roadmap ([#2000](https://github.com/paruff/fawkes/issues/2000)) ([09b4e69](https://github.com/paruff/fawkes/commit/09b4e69fed47cf2d00be6fdb55db697e173147cc)), closes [#1573](https://github.com/paruff/fawkes/issues/1573)

## [0.3.101](https://github.com/paruff/fawkes/compare/v0.3.100...v0.3.101) (2026-09-12)


### Fixed

* **rag:** add scripts/ and indexers/ to Dockerfile COPY ([#1998](https://github.com/paruff/fawkes/issues/1998)) ([0e393fd](https://github.com/paruff/fawkes/commit/0e393fd70147211aec33d73d283c784324b8267b)), closes [#1693](https://github.com/paruff/fawkes/issues/1693)

## [0.3.100](https://github.com/paruff/fawkes/compare/v0.3.99...v0.3.100) (2026-09-11)


### Chores

* **security:** add scoped minimatch+brace-expansion npm overrides ([#1996](https://github.com/paruff/fawkes/issues/1996)) ([e66c51a](https://github.com/paruff/fawkes/commit/e66c51a8868d542317ce477ada5327dd5ea89fe9))

## [0.3.99](https://github.com/paruff/fawkes/compare/v0.3.98...v0.3.99) (2026-09-11)


### Chores

* **deps:** bump AWS SDK for Go v2 in tests/terratest ([#1994](https://github.com/paruff/fawkes/issues/1994)) ([f7ff24f](https://github.com/paruff/fawkes/commit/f7ff24f1c9a35996db8936c8005dcd85673f4469)), closes [#1568](https://github.com/paruff/fawkes/issues/1568)

## [0.3.98](https://github.com/paruff/fawkes/compare/v0.3.97...v0.3.98) (2026-09-11)


### Fixed

* **scripts:** use KUBECONFIG from TF outputs in deploy_argocd ([#1990](https://github.com/paruff/fawkes/issues/1990)) ([dc3fda6](https://github.com/paruff/fawkes/commit/dc3fda67f0aa9554c1d6b953b0f7b7573bcc9738)), closes [#1972](https://github.com/paruff/fawkes/issues/1972)


### Chores

* **deps:** add ip-address and picomatch npm overrides ([#1991](https://github.com/paruff/fawkes/issues/1991)) ([9804144](https://github.com/paruff/fawkes/commit/9804144cd2f8bb94318f669e803320e82e990d83)), closes [#1567](https://github.com/paruff/fawkes/issues/1567)
* **security:** bump tar override to &gt;=7.5.7 for CVE-2026-24842 ([#1992](https://github.com/paruff/fawkes/issues/1992)) ([9130e25](https://github.com/paruff/fawkes/commit/9130e25a21a9c1883c486a69c04be0d599f6ee6c)), closes [#1566](https://github.com/paruff/fawkes/issues/1566)

## [0.3.97](https://github.com/paruff/fawkes/compare/v0.3.96...v0.3.97) (2026-09-11)


### Docs

* alpha audit fixes for README, guides, and links ([#1988](https://github.com/paruff/fawkes/issues/1988)) ([60e0fc8](https://github.com/paruff/fawkes/commit/60e0fc8f8e432daadba8be43e4e650b1b72eea09))

## [0.3.96](https://github.com/paruff/fawkes/compare/v0.3.95...v0.3.96) (2026-09-10)


### Fixed

* add trailing newline to scripts/README.md ([#1986](https://github.com/paruff/fawkes/issues/1986)) ([38c687e](https://github.com/paruff/fawkes/commit/38c687e2651dbfc81f5d4f7701ae44394dfd095f))

## [0.3.95](https://github.com/paruff/fawkes/compare/v0.3.94...v0.3.95) (2026-09-10)


### Fixed

* Added KL-13: Trivy --ignore-unfixed policy doc ([#1984](https://github.com/paruff/fawkes/issues/1984)) ([cf32e04](https://github.com/paruff/fawkes/commit/cf32e0476fa2d68de3e889227e63315b169f9a24))

## [0.3.94](https://github.com/paruff/fawkes/compare/v0.3.93...v0.3.94) (2026-09-10)


### Fixed

* Removed hardcoded storageClass: standard from 4 PVCs ([#1981](https://github.com/paruff/fawkes/issues/1981)) ([7ce929e](https://github.com/paruff/fawkes/commit/7ce929e1d310a6c5f9c19b58927ee4b67fac1dad))

## [0.3.93](https://github.com/paruff/fawkes/compare/v0.3.92...v0.3.93) (2026-09-10)


### Fixed

* **argocd:** honor helm.valuesObject in the platform ApplicationSet template ([#1979](https://github.com/paruff/fawkes/issues/1979)) ([fca4819](https://github.com/paruff/fawkes/commit/fca48196d4ee57f534c1dc285129300e3697075a))
* **platform:** remove hardcoded storageClassName: standard ([#1980](https://github.com/paruff/fawkes/issues/1980)) ([28619d5](https://github.com/paruff/fawkes/commit/28619d5a25218e329a011098c121e90d6850594a))
* **scripts:** land homelab unattended-startup files missed by PR [#1974](https://github.com/paruff/fawkes/issues/1974) ([#1978](https://github.com/paruff/fawkes/issues/1978)) ([71cc572](https://github.com/paruff/fawkes/commit/71cc572bb388647e12b7dad681401455bf0e9927))

## [0.3.92](https://github.com/paruff/fawkes/compare/v0.3.91...v0.3.92) (2026-09-09)


### Chores

* **argocd:** scope platform ApplicationSet to alpha-only apps ([#1973](https://github.com/paruff/fawkes/issues/1973)) ([7729d3e](https://github.com/paruff/fawkes/commit/7729d3eec2f49d1c7882c8a0fc91e15714a69942))

## [0.3.91](https://github.com/paruff/fawkes/compare/v0.3.90...v0.3.91) (2026-09-09)


### Fixed

* **azure:** add missing service_endpoint for storage account network ACL ([#1970](https://github.com/paruff/fawkes/issues/1970)) ([891e7ea](https://github.com/paruff/fawkes/commit/891e7ea79bc8374a401facf07052cd75d1b7b9c9))

## [0.3.90](https://github.com/paruff/fawkes/compare/v0.3.89...v0.3.90) (2026-09-09)


### Fixed

* Documented canary decision, manifests pending. ([#1968](https://github.com/paruff/fawkes/issues/1968)) ([69a46aa](https://github.com/paruff/fawkes/commit/69a46aa20da0a2f5afe2bdaa9f03e66953e8a8cb))

## [0.3.89](https://github.com/paruff/fawkes/compare/v0.3.88...v0.3.89) (2026-09-09)


### Fixed

* New progressive-delivery plane script ([#1966](https://github.com/paruff/fawkes/issues/1966)) ([7c8efdd](https://github.com/paruff/fawkes/commit/7c8efdd2ea0a4c10fc874f35c68782dfe38c5f2f))

## [0.3.88](https://github.com/paruff/fawkes/compare/v0.3.87...v0.3.88) (2026-09-09)


### Fixed

* Added Argo Rollouts controller ArgoCD Application ([#1963](https://github.com/paruff/fawkes/issues/1963)) ([00c19ff](https://github.com/paruff/fawkes/commit/00c19ff393c9819bd9cfc29c806888b6d8ae10eb))

## [0.3.87](https://github.com/paruff/fawkes/compare/v0.3.86...v0.3.87) (2026-09-09)


### Fixed

* Created Backstage OAuth SealedSecret + kustomization update ([#1960](https://github.com/paruff/fawkes/issues/1960)) ([fec0c69](https://github.com/paruff/fawkes/commit/fec0c69a84e5f674def13ac5867672ebea0b7bed))
* **opencode:** switch strong model to free opencode/nemotron-3-ultra-free ([#1961](https://github.com/paruff/fawkes/issues/1961)) ([4388b21](https://github.com/paruff/fawkes/commit/4388b21f8889c3d1f2df0e0804545a5dce9a3bd4))

## [0.3.86](https://github.com/paruff/fawkes/compare/v0.3.85...v0.3.86) (2026-09-09)


### Fixed

* **opencode:** remove deepseek-v4-flash-free, switch default to mimo-v2.5-free ([#1956](https://github.com/paruff/fawkes/issues/1956)) ([d5d3a41](https://github.com/paruff/fawkes/commit/d5d3a413bde550736526ee5e405d80572c8f6a45))

## [0.3.85](https://github.com/paruff/fawkes/compare/v0.3.84...v0.3.85) (2026-09-09)


### Fixed

* Fixed sonar.branch.name=main in Tekton pipeline ([#1952](https://github.com/paruff/fawkes/issues/1952)) ([a465e8f](https://github.com/paruff/fawkes/commit/a465e8fb7b7158032f6cf7b702be8c3461ef4d57))
* Opencode workflow copied to tracer-bullet; needs API keys ([#1954](https://github.com/paruff/fawkes/issues/1954)) ([5776632](https://github.com/paruff/fawkes/commit/5776632dc80ddde9fbd26f6a7bbe8bf30b983bf9))

## [0.3.84](https://github.com/paruff/fawkes/compare/v0.3.83...v0.3.84) (2026-09-09)


### Chores

* **opencode:** bump action pin to v1.18.30 ([#1951](https://github.com/paruff/fawkes/issues/1951)) ([690fbcf](https://github.com/paruff/fawkes/commit/690fbcfc30c0da614fb43844da3b5ba4eeab850c))

## [0.3.83](https://github.com/paruff/fawkes/compare/v0.3.82...v0.3.83) (2026-09-09)


### Chores

* **deps-dev:** bump svgo ([#1923](https://github.com/paruff/fawkes/issues/1923)) ([5679c8a](https://github.com/paruff/fawkes/commit/5679c8a93760e7da05457663c7d19709591c96a8))

## [0.3.82](https://github.com/paruff/fawkes/compare/v0.3.81...v0.3.82) (2026-09-08)


### Chores

* **devlake:** upgrade to 1.0.3-beta15 (latest available) ([#1920](https://github.com/paruff/fawkes/issues/1920)) ([a3ed623](https://github.com/paruff/fawkes/commit/a3ed623ac9782667b85c1d3e421374688be3e35c))

## [0.3.81](https://github.com/paruff/fawkes/compare/v0.3.80...v0.3.81) (2026-09-08)


### Added

* **golden-path:** record GitHub Deployment for DORA tracking (KL-12) ([#1917](https://github.com/paruff/fawkes/issues/1917)) ([7f70b84](https://github.com/paruff/fawkes/commit/7f70b845af29a94ac99ea6d9c4d92130139184b1))

## [0.3.80](https://github.com/paruff/fawkes/compare/v0.3.79...v0.3.80) (2026-09-08)


### Docs

* resolve KL-09, add and resolve KL-11, add KL-12 ([#1915](https://github.com/paruff/fawkes/issues/1915)) ([99c04e6](https://github.com/paruff/fawkes/commit/99c04e6ca826170ea56abfaa6765a3f0ad592d0b))

## [0.3.79](https://github.com/paruff/fawkes/compare/v0.3.78...v0.3.79) (2026-09-08)


### Fixed

* **golden-path:** repair acceptance-test scripts and add weekly CI run ([#1913](https://github.com/paruff/fawkes/issues/1913)) ([66f915d](https://github.com/paruff/fawkes/commit/66f915d9bbd7b2c44d2e87a8d498926b17e09680))

## [0.3.78](https://github.com/paruff/fawkes/compare/v0.3.77...v0.3.78) (2026-09-08)


### Added

* **argocd:** complete live cutover to platform-applicationset ([#1910](https://github.com/paruff/fawkes/issues/1910)) ([224f84c](https://github.com/paruff/fawkes/commit/224f84c54e7047c62f7e899bcda6cb7e6c559493))


### Docs

* reflect tracer-bullet's extraction to external golden-path repos ([#1911](https://github.com/paruff/fawkes/issues/1911)) ([f47c1f9](https://github.com/paruff/fawkes/commit/f47c1f9647509539edad54589fd3695843101dbf))

## [0.3.77](https://github.com/paruff/fawkes/compare/v0.3.76...v0.3.77) (2026-09-07)


### Fixed

* **tekton:** don't block golden-path pipeline on unfixable CVEs ([#1907](https://github.com/paruff/fawkes/issues/1907)) ([7e23624](https://github.com/paruff/fawkes/commit/7e236240551055188e72213a1129f3796d1d2d16))

## [0.3.76](https://github.com/paruff/fawkes/compare/v0.3.75...v0.3.76) (2026-09-07)


### Added

* **tekton:** don't block golden-path pipeline on SonarCloud gate result ([#1904](https://github.com/paruff/fawkes/issues/1904)) ([31c7e6d](https://github.com/paruff/fawkes/commit/31c7e6dffe1dc4374fdc6e853923e26d0350bd78))


### Fixed

* **otel-collector:** enable Service creation for daemonset mode ([#1905](https://github.com/paruff/fawkes/issues/1905)) ([1c66fb5](https://github.com/paruff/fawkes/commit/1c66fb573ac7322591264d4ee682ccdbef66fc20))

## [0.3.75](https://github.com/paruff/fawkes/compare/v0.3.74...v0.3.75) (2026-09-07)


### Fixed

* **tekton:** correct default SonarCloud organization key ([#1902](https://github.com/paruff/fawkes/issues/1902)) ([59de051](https://github.com/paruff/fawkes/commit/59de05130e373dd211de8ae0e77cf7d6689d1ebb))

## [0.3.74](https://github.com/paruff/fawkes/compare/v0.3.73...v0.3.74) (2026-09-07)


### Fixed

* **otel-collector:** disable deprecated component name rewriting ([#1900](https://github.com/paruff/fawkes/issues/1900)) ([b4ec9d0](https://github.com/paruff/fawkes/commit/b4ec9d044a24f160957729cf6f4c0316c9ffed26))

## [0.3.73](https://github.com/paruff/fawkes/compare/v0.3.72...v0.3.73) (2026-09-07)


### Fixed

* **loki:** define storage.filesystem so the chart actually renders ([#1898](https://github.com/paruff/fawkes/issues/1898)) ([7c64559](https://github.com/paruff/fawkes/commit/7c64559c353d4b97b5270037c72069177fe28fae))

## [0.3.72](https://github.com/paruff/fawkes/compare/v0.3.71...v0.3.72) (2026-09-07)


### Added

* **observability:** consolidate onto prometheus-stack's Grafana ([#1895](https://github.com/paruff/fawkes/issues/1895)) ([0b8b499](https://github.com/paruff/fawkes/commit/0b8b499178eda729ea60aa7c835fced5f99ab374))
* **tekton:** switch golden-path pipeline quality gate to SonarCloud ([#1896](https://github.com/paruff/fawkes/issues/1896)) ([2c9ca55](https://github.com/paruff/fawkes/commit/2c9ca5598d9afbce8470e333fe7f9d5131d99408))

## [0.3.71](https://github.com/paruff/fawkes/compare/v0.3.70...v0.3.71) (2026-09-07)


### Fixed

* **devlake:** raise lake probe timing to survive its plugin load time ([#1893](https://github.com/paruff/fawkes/issues/1893)) ([12eed6b](https://github.com/paruff/fawkes/commit/12eed6bb1435eb1aa46b39c379713bb01404b4ec))

## [0.3.70](https://github.com/paruff/fawkes/compare/v0.3.69...v0.3.70) (2026-09-07)


### Chores

* **release:** switch release-please to alpha pre-releases ([#1891](https://github.com/paruff/fawkes/issues/1891)) ([1b0d577](https://github.com/paruff/fawkes/commit/1b0d577f8ea19da6efb5399c8effbebd459c928f))

## [0.3.69](https://github.com/paruff/fawkes/compare/v0.3.68...v0.3.69) (2026-09-07)


### Added

* **tracer-bullet:** add phase-based ApplicationSets (alpha/beta/prod) ([#1889](https://github.com/paruff/fawkes/issues/1889)) ([0d51a42](https://github.com/paruff/fawkes/commit/0d51a42173fbadcefe8db379c31e08eaeead6d7b))

## [0.3.68](https://github.com/paruff/fawkes/compare/v0.3.67...v0.3.68) (2026-09-07)


### Added

* **tracer-bullet:** add ArgoCD Application to sync tracer-bullet-gitops ([#1887](https://github.com/paruff/fawkes/issues/1887)) ([ef667bc](https://github.com/paruff/fawkes/commit/ef667bcfca358a02bf9c4773440b0310df7f52a2))

## [0.3.67](https://github.com/paruff/fawkes/compare/v0.3.66...v0.3.67) (2026-09-07)


### Added

* **observability:** migrate log storage from OpenSearch to Loki ([#1885](https://github.com/paruff/fawkes/issues/1885)) ([949f910](https://github.com/paruff/fawkes/commit/949f9107451335be64832e1fe37db5ada5dc22e9))

## [0.3.66](https://github.com/paruff/fawkes/compare/v0.3.65...v0.3.66) (2026-09-07)


### Fixed

* **ci:** remove stale detect-secrets check in security-integration job ([#1883](https://github.com/paruff/fawkes/issues/1883)) ([32f0ea6](https://github.com/paruff/fawkes/commit/32f0ea610247dbb5215f6cc6494e201220503fe3))

## [0.3.65](https://github.com/paruff/fawkes/compare/v0.3.64...v0.3.65) (2026-09-07)


### Fixed

* **ci:** fix invalid code-quality.yml workflow schema (P0, breaks all PRs) ([#1880](https://github.com/paruff/fawkes/issues/1880)) ([8dcd4e7](https://github.com/paruff/fawkes/commit/8dcd4e7659b4c59cb1ac23be5f49f6c1f37067d3))


### Docs

* **security-plane:** pin example base image tag in secure Dockerfile template ([#1881](https://github.com/paruff/fawkes/issues/1881)) ([2c31245](https://github.com/paruff/fawkes/commit/2c31245ed964fe6cdc3f5ccfc9766ace64d9196c))

## [0.3.64](https://github.com/paruff/fawkes/compare/v0.3.63...v0.3.64) (2026-09-07)


### Chores

* **deps-dev:** bump ruff from 0.16.5 to 0.16.6 ([#1870](https://github.com/paruff/fawkes/issues/1870)) ([d6c9076](https://github.com/paruff/fawkes/commit/d6c9076a8078ce0d6af1eeb46649cb95cf4a3ca4))
* **deps:** bump docker/setup-qemu-action from 4.2.0 to 4.3.0 ([#1874](https://github.com/paruff/fawkes/issues/1874)) ([5ad606f](https://github.com/paruff/fawkes/commit/5ad606facd74bdf9ab9e3a6abfe4c90f768c7770))
* **deps:** bump googleapis/release-please-action from 4.4.1 to 5.0.0 ([#1875](https://github.com/paruff/fawkes/issues/1875)) ([e1e4bf2](https://github.com/paruff/fawkes/commit/e1e4bf254240bb88f361921d6d208f5e77af13b6))
* **deps:** bump helm/kind-action from 1.14.0 to 1.15.0 ([#1876](https://github.com/paruff/fawkes/issues/1876)) ([bd389aa](https://github.com/paruff/fawkes/commit/bd389aa18504b28d7a2316da3b38a4361dcf5863))
* **deps:** bump the github-actions-patch group with 2 updates ([#1873](https://github.com/paruff/fawkes/issues/1873)) ([ef797de](https://github.com/paruff/fawkes/commit/ef797de3db02056fbc9c74aec8d5b2a3f7ee8cb6))

## [0.3.63](https://github.com/paruff/fawkes/compare/v0.3.62...v0.3.63) (2026-09-07)


### Chores

* **deps-dev:** bump gitpython from 3.1.60 to 3.1.61 ([#1867](https://github.com/paruff/fawkes/issues/1867)) ([480448c](https://github.com/paruff/fawkes/commit/480448c549832d54e5a1b856b1043e55e986def0))
* **deps-dev:** bump ipython from 9.17.0 to 9.17.1 ([#1869](https://github.com/paruff/fawkes/issues/1869)) ([686a385](https://github.com/paruff/fawkes/commit/686a385285ce59799c84ad3c2f2df58d4c128e7e))
* **deps-dev:** bump pylint from 4.0.7 to 4.0.8 ([#1868](https://github.com/paruff/fawkes/issues/1868)) ([8d6ba35](https://github.com/paruff/fawkes/commit/8d6ba3522b6780b3548345989fd6d079127cf08e))
* **deps-dev:** bump redis from 5.0.1 to 8.1.0 ([#1871](https://github.com/paruff/fawkes/issues/1871)) ([55de317](https://github.com/paruff/fawkes/commit/55de31757ebc213e017c755f878b776e10cf679a))
* **deps:** bump hashicorp/azurerm from 5.3.0 to 5.4.0 in /infra/azure ([#1866](https://github.com/paruff/fawkes/issues/1866)) ([7f37bb1](https://github.com/paruff/fawkes/commit/7f37bb1ea7c4554bac1a032425ee8401fd1449e5))

## [0.3.62](https://github.com/paruff/fawkes/compare/v0.3.61...v0.3.62) (2026-09-06)


### Fixed

* **ci:** require write access before opencode workflow can trigger ([#1861](https://github.com/paruff/fawkes/issues/1861)) ([26b0249](https://github.com/paruff/fawkes/commit/26b02498a593f90031a478870e6ad301cd7760b4))

## [0.3.61](https://github.com/paruff/fawkes/compare/v0.3.60...v0.3.61) (2026-09-06)


### Added

* **argocd:** implement ApplicationSet migration + real render-check CI ([#1842](https://github.com/paruff/fawkes/issues/1842)) ([#1853](https://github.com/paruff/fawkes/issues/1853)) ([ebf2a95](https://github.com/paruff/fawkes/commit/ebf2a957b6980b54407002c80475f6071dda3ce5))

## [0.3.60](https://github.com/paruff/fawkes/compare/v0.3.59...v0.3.60) (2026-09-06)


### Fixed

* **argocd:** remove stale duplicate tekton Application definition ([#1851](https://github.com/paruff/fawkes/issues/1851)) ([90abf27](https://github.com/paruff/fawkes/commit/90abf272455d6564baf2782d2f34f376b607115c))

## [0.3.59](https://github.com/paruff/fawkes/compare/v0.3.58...v0.3.59) (2026-09-06)


### Docs

* multi-provider git source and container registry setup guide ([#1849](https://github.com/paruff/fawkes/issues/1849)) ([2f8ea5b](https://github.com/paruff/fawkes/commit/2f8ea5bf05a4bab42a042930f967051dc8689eea))


### Chores

* **platform:** move non-Phase-1 apps out of the local deploy path ([#1845](https://github.com/paruff/fawkes/issues/1845)) ([61af0c9](https://github.com/paruff/fawkes/commit/61af0c975d3fb1295e0f16b52d1590e8c326ef1e))

## [0.3.58](https://github.com/paruff/fawkes/compare/v0.3.57...v0.3.58) (2026-09-06)


### Added

* **tekton:** add SonarQube scan (quality, bugs, coverage) to golden path ([#1847](https://github.com/paruff/fawkes/issues/1847)) ([de46953](https://github.com/paruff/fawkes/commit/de46953e3a3a8a3a51c21838b22ce5c1b18325f2))


### Fixed

* **argocd:** detect silent password-reset failure, add real login check ([#1846](https://github.com/paruff/fawkes/issues/1846)) ([985ac6d](https://github.com/paruff/fawkes/commit/985ac6d1c7a0f058c68a39750224f99c3bc91ca7))

## [0.3.57](https://github.com/paruff/fawkes/compare/v0.3.56...v0.3.57) (2026-09-06)


### Fixed

* **argocd:** resolve bootstrap namespace mismatch and app-of-apps collision ([#1843](https://github.com/paruff/fawkes/issues/1843)) ([68ad766](https://github.com/paruff/fawkes/commit/68ad766bf110d113ab0c90920514096ea7a46977))

## [0.3.56](https://github.com/paruff/fawkes/compare/v0.3.55...v0.3.56) (2026-09-06)


### Added

* **prometheus:** upgrade kube-prometheus-stack to 89.2.2 ([#1735](https://github.com/paruff/fawkes/issues/1735)) ([#1839](https://github.com/paruff/fawkes/issues/1839)) ([5056da7](https://github.com/paruff/fawkes/commit/5056da79bbf8d3143eaa248861f99e84a0dfa8a4))

## [0.3.55](https://github.com/paruff/fawkes/compare/v0.3.54...v0.3.55) (2026-09-06)


### Fixed

* **gitops:** consolidate three competing ArgoCD bootstrap mechanisms ([#1837](https://github.com/paruff/fawkes/issues/1837)) ([1302f70](https://github.com/paruff/fawkes/commit/1302f70500242dc1b8258fcefca173e1b76a10bd))

## [0.3.54](https://github.com/paruff/fawkes/compare/v0.3.53...v0.3.54) (2026-09-06)


### Added

* **observability:** upgrade otel-collector, Tempo, OpenSearch Dashboards ([#1737](https://github.com/paruff/fawkes/issues/1737), [#1738](https://github.com/paruff/fawkes/issues/1738)) ([#1835](https://github.com/paruff/fawkes/issues/1835)) ([8ecc8bb](https://github.com/paruff/fawkes/commit/8ecc8bbf12c4a5ff67bc12ac01f6b49413de4bbe))

## [0.3.53](https://github.com/paruff/fawkes/compare/v0.3.52...v0.3.53) (2026-09-06)


### Fixed

* **observability:** unblock log shipping, add Tempo/OpenSearch datasources ([#1833](https://github.com/paruff/fawkes/issues/1833)) ([963ed7d](https://github.com/paruff/fawkes/commit/963ed7d4538a7d4b6878e55fcae1b9a26543267d))

## [0.3.52](https://github.com/paruff/fawkes/compare/v0.3.51...v0.3.52) (2026-09-06)


### Added

* **tekton:** add the Phase 1 golden path pipeline ([#1804](https://github.com/paruff/fawkes/issues/1804)) ([#1830](https://github.com/paruff/fawkes/issues/1830)) ([4e5219d](https://github.com/paruff/fawkes/commit/4e5219d7f000cc9db319f14055747235d180f518))

## [0.3.51](https://github.com/paruff/fawkes/compare/v0.3.50...v0.3.51) (2026-09-06)


### Fixed

* **sonarqube:** fix dead chart repo URL, bump to latest stable ([#1828](https://github.com/paruff/fawkes/issues/1828)) ([b0f5c51](https://github.com/paruff/fawkes/commit/b0f5c51a7fef6c0db3e53be996883ee54d786194))
* **tekton:** fix webhook listener RBAC - CrashLoopBackOff on cluster-scoped resources ([#1827](https://github.com/paruff/fawkes/issues/1827)) ([69e0b2e](https://github.com/paruff/fawkes/commit/69e0b2e58252a9c579d2f5df2a24782844ed802b))

## [0.3.50](https://github.com/paruff/fawkes/compare/v0.3.49...v0.3.50) (2026-09-06)


### Fixed

* **devlake:** unblock deploy - dev-mode secrets, fix ExternalSecret bugs ([#1825](https://github.com/paruff/fawkes/issues/1825)) ([6c6b61d](https://github.com/paruff/fawkes/commit/6c6b61d7b11d41a40373b08763973849f19b5410))

## [0.3.49](https://github.com/paruff/fawkes/compare/v0.3.48...v0.3.49) (2026-09-05)


### Added

* **tekton:** wire in [#1660](https://github.com/paruff/fawkes/issues/1660)'s GitHub webhook skeleton ([#1823](https://github.com/paruff/fawkes/issues/1823)) ([d9c8594](https://github.com/paruff/fawkes/commit/d9c85940616f7814b96fa489c5f084bf1ef2f9d8))

## [0.3.48](https://github.com/paruff/fawkes/compare/v0.3.47...v0.3.48) (2026-09-05)


### Added

* **a11y:** note pending metrics in accessibility dashboard ([#1700](https://github.com/paruff/fawkes/issues/1700)) ([e50505a](https://github.com/paruff/fawkes/commit/e50505abe99e110492a7da6eeedea4265f50975b))
* **a11y:** provision accessibility dashboard and document program ([#1690](https://github.com/paruff/fawkes/issues/1690)) ([0d003fb](https://github.com/paruff/fawkes/commit/0d003fb2268cd5e62998169e926d5957b6635293))
* add GitOps lifecycle gates to fawkes ([6232d9b](https://github.com/paruff/fawkes/commit/6232d9ba585e67385b87d8d233687f0dd4124b9a))
* add GitOps lifecycle gates to fawkes ([5d41b8b](https://github.com/paruff/fawkes/commit/5d41b8bc4bf75fb85d4837579639edb871f0934e))
* **ci:** add release-please automated release proposals ([#1674](https://github.com/paruff/fawkes/issues/1674)) ([63115f6](https://github.com/paruff/fawkes/commit/63115f6e713df688ca177f659dcd204b8236879e))
* **ci:** extend golden path to anomaly-detection; fix GitOps commit race ([#1791](https://github.com/paruff/fawkes/issues/1791)) ([7ae29ed](https://github.com/paruff/fawkes/commit/7ae29edc874de68dc27028f42fa0f43539a2ad14))
* **ci:** route [security]/[feature] tags to nvidia nemotron-3 ([a9fc3b5](https://github.com/paruff/fawkes/commit/a9fc3b53532e93acf96d6ff971ca205b74f0e103))
* **ci:** route [security]/[feature] tags to NVIDIA nemotron-3 ([50e0b78](https://github.com/paruff/fawkes/commit/50e0b78253778c41a34cc69e49c2b385cd50eb30))
* **dora-metrics:** deploy DORA metrics exporter via ArgoCD ([f86aeee](https://github.com/paruff/fawkes/commit/f86aeee0b11c3bfa4f40683b7311861de3c409a5))
* **dora-metrics:** deploy the DORA metrics exporter via ArgoCD ([cc8ac6e](https://github.com/paruff/fawkes/commit/cc8ac6e063b997a37b3d8151a0d9e6c238870804))
* **golden-path:** add Security, Resources, and DevEx verification planes ([#1777](https://github.com/paruff/fawkes/issues/1777)) ([7503ecd](https://github.com/paruff/fawkes/commit/7503ecd9f6072e7cfed723c7518448ae7c89d81b))
* **infra:** add IRSA support to eks-namespace module, wire for tracer-bullet ([3723b3d](https://github.com/paruff/fawkes/commit/3723b3d7e30d7847d66a89a30f8effd06370636b))
* **infra:** add Terraform bootstrap for state S3+DynamoDB backend ([55871ac](https://github.com/paruff/fawkes/commit/55871acf14890ec73e4f1e7c235b123711174af3))
* **tekton:** Phase 1 - deploy controllers + GitHub webhook skeleton ([#1743](https://github.com/paruff/fawkes/issues/1743)) ([5931868](https://github.com/paruff/fawkes/commit/59318683d19728ec1a516a9ddf17b16f493fd12b))
* **tekton:** propose deploying Tekton Pipelines + Triggers ([#1659](https://github.com/paruff/fawkes/issues/1659)) ([#1809](https://github.com/paruff/fawkes/issues/1809)) ([a52a7c0](https://github.com/paruff/fawkes/commit/a52a7c023ef443f82f16602621bf4bfee6aa2be7))


### Fixed

* Added python-patch group to dependabot.yml for weekly patch PRs ([#1654](https://github.com/paruff/fawkes/issues/1654)) ([7ad9168](https://github.com/paruff/fawkes/commit/7ad91688504997455d4af4e1a9f1f675094b2aeb))
* Added securityContext to all 4 Penpot deployments ([#1665](https://github.com/paruff/fawkes/issues/1665)) ([09fc629](https://github.com/paruff/fawkes/commit/09fc629b10274d435fb5012c0fff78dbc36c036a))
* apply Prettier formatting to markdown files failing CI ([844065d](https://github.com/paruff/fawkes/commit/844065d48b4ba3c4b57c4a25c987bbfdc6cf2772))
* **ci:** add -upgrade to terraform init to resolve lock file staleness ([b8e7b04](https://github.com/paruff/fawkes/commit/b8e7b044655d6469b4c041290eda44085cbdcdcf))
* **ci:** bump go-version 1.24 -&gt; 1.25 to match terratest go.mod requirement ([ca4e8f6](https://github.com/paruff/fawkes/commit/ca4e8f64a9da32318a1a68da2858b8fbe508ef99))
* **ci:** call main-ci-guard reusable workflow at job level ([272d3c5](https://github.com/paruff/fawkes/commit/272d3c51d9e46f51c7d1e83f0e2493defbdc3bb6))
* **ci:** call main-ci-guard reusable workflow at job level ([e38fddc](https://github.com/paruff/fawkes/commit/e38fddc71758218390a28606afec829f6dda16ac))
* **ci:** clear stale git auth header before normalize-step push ([#1641](https://github.com/paruff/fawkes/issues/1641)) ([2994e64](https://github.com/paruff/fawkes/commit/2994e645f29104aa4827f592aca4c492b84f96ef))
* **ci:** consolidate pre-commit hooks, replace black/flake8 with ruff, unify secret scanning ([824573b](https://github.com/paruff/fawkes/commit/824573b79b17b6c1473b6c7803151802ed297f03))
* **ci:** correct nemotron pricing note, fix terraform-install hang ([7cfe765](https://github.com/paruff/fawkes/commit/7cfe765ba4e3129aedd0ed71c16edf3151b2b5b5))
* **ci:** enforce commit convention via pre-commit commit-msg hook ([06e3ef9](https://github.com/paruff/fawkes/commit/06e3ef9278480360dffaee596911e251a6d05e22))
* **ci:** enforce commit convention via pre-commit commit-msg hook ([aeb58ee](https://github.com/paruff/fawkes/commit/aeb58ee72b1d9561b47480a60363b52960af0edb))
* **ci:** fix model provider id, wire up NVIDIA/Gemini, add skills ([3ae251e](https://github.com/paruff/fawkes/commit/3ae251e619fc490c12ee491a234b510ab8b2137a))
* **ci:** fix NVIDIA nemotron model id, doubled prefix required ([70d14c3](https://github.com/paruff/fawkes/commit/70d14c30f9e78e5508b6c072c1115d61efdd8daf))
* **ci:** fix NVIDIA nemotron model id, doubled prefix required ([fa31b01](https://github.com/paruff/fawkes/commit/fa31b0123fb15ad512217b2eeb34bc303021502f))
* **ci:** grant actions:read permission for Main CI Guard reusable workflow ([08c2141](https://github.com/paruff/fawkes/commit/08c2141cdb46697b45321b44a750762f54f5e81b))
* **ci:** grant actions:read permission for Main CI Guard reusable workflow ([041c442](https://github.com/paruff/fawkes/commit/041c442fb39cb894ce3fa7d50f7728fdc6b4f31f))
* **ci:** grant actions:write for opencode CLI caching ([17e4ec5](https://github.com/paruff/fawkes/commit/17e4ec5887c64e2d9c8404b36e48ad5f8b4f3630))
* **ci:** grant actions:write so opencode CLI cache can save ([4f29599](https://github.com/paruff/fawkes/commit/4f2959960704b286e2986e40a047437fa97181bc))
* **ci:** install syft before SBOM attestation in reusable-image-signing ([#1765](https://github.com/paruff/fawkes/issues/1765)) ([6f0b09f](https://github.com/paruff/fawkes/commit/6f0b09f894cbc76bf2dc55a55c44c7f7e31340cc))
* **ci:** install terraform/tflint, fix ask-permission hang ([ff84ebb](https://github.com/paruff/fawkes/commit/ff84ebbebfbdb89defbad423f8430f95fd7e1c5d))
* **ci:** make pre-commit checks PR-scoped and non-mutating ([a7cfdb4](https://github.com/paruff/fawkes/commit/a7cfdb4b2811c384e749cf7ebc5d316c3467abec))
* **ci:** mechanically normalize non-compliant opencode commits ([4aa1762](https://github.com/paruff/fawkes/commit/4aa17624dd3ce5836119671822241f41c582a6d3))
* **ci:** mechanically normalize non-compliant opencode commits ([0b1d05e](https://github.com/paruff/fawkes/commit/0b1d05ee818be8134c3111549967f6834240e20e))
* **ci:** pass needs context via env, not invalid inputs.x ref ([#1666](https://github.com/paruff/fawkes/issues/1666)) ([472fbf5](https://github.com/paruff/fawkes/commit/472fbf5426e6e83cca06921feeadaebdfea4c8c5))
* **ci:** pin mcp-k8s-server image to python 3.13.14 ([5565eff](https://github.com/paruff/fawkes/commit/5565eff148a6de9380632d888c4883d4263712ad))
* **ci:** pin Trivy to v0.74.0 in reusable-security-scanning.yml ([#1771](https://github.com/paruff/fawkes/issues/1771)) ([9ceee8b](https://github.com/paruff/fawkes/commit/9ceee8b52f7981f22891d9595c08b8a43254ba32))
* **ci:** raise opencode timeout, update actions, fix git identity ([30ef61e](https://github.com/paruff/fawkes/commit/30ef61e9e24429a3338d46d8ac022cfa5c3fee80))
* **ci:** raise opencode timeout, update pinned actions ([578831e](https://github.com/paruff/fawkes/commit/578831e0ae3cf7a47d26267e6b45ddc6b33e629c))
* **ci:** reduce Terraform cache to global plugin cache only to prevent disk exhaustion ([bab4896](https://github.com/paruff/fawkes/commit/bab4896bcad68c50167294cc736e0bb99faf7815))
* **ci:** remove commit-msg hook, add live model resolver ([#1630](https://github.com/paruff/fawkes/issues/1630)) ([68f8894](https://github.com/paruff/fawkes/commit/68f8894240f93688033f50c555a2294d3ac17f05))
* **ci:** remove duplicate `main-ci-guard` job key in main-ci-guard.yml ([f171bff](https://github.com/paruff/fawkes/commit/f171bffd2f7a2c64be2a1c7a89da2a0ee9e93649))
* **ci:** remove duplicate main-ci-guard job key in main-ci-guard.yml ([c78b8da](https://github.com/paruff/fawkes/commit/c78b8dac7ad2878addd0c4796d3897ba22d94593))
* **ci:** remove Prettier from pre-commit and CI pipeline ([cfb09c0](https://github.com/paruff/fawkes/commit/cfb09c08156ac2b5d8a3df33f35c25ea1f77e082))
* **ci:** remove Prettier from pre-commit and CI pipeline ([28900e7](https://github.com/paruff/fawkes/commit/28900e7cffca2fe505fcc68cb906fa11eb39361b))
* **ci:** repair broken opencode.yml workflow ([7a80317](https://github.com/paruff/fawkes/commit/7a803173462537db8b1caf4011988ecbae7e46b6))
* **ci:** repair broken opencode.yml workflow ([b5eaf1c](https://github.com/paruff/fawkes/commit/b5eaf1c9e4edbc19bb1fd86f1bcb3ff0ee23e0d7))
* **ci:** repair pre-existing CI failures on main ([3277f8c](https://github.com/paruff/fawkes/commit/3277f8c405b0b777446242c08caf68a4cb36724d))
* **ci:** repair pre-existing CI failures on main ([a60ac3a](https://github.com/paruff/fawkes/commit/a60ac3a8cf1b61846f4cc07e1a7a13a2164ecb2e))
* **ci:** repair reusable-lint.yml indentation and pin valid Trivy tag ([abbdcb6](https://github.com/paruff/fawkes/commit/abbdcb65e56384d086015ff4d4f31d9cc9c95739))
* **ci:** repair reusable-lint.yml indentation and pin valid Trivy tag ([9ba8076](https://github.com/paruff/fawkes/commit/9ba807675fbbfb157b4f1fabf9400e65f2c0fe4c))
* **ci:** resolve CodeQL XSS, Trivy root-user, and missing tfsec binary ([12af4ed](https://github.com/paruff/fawkes/commit/12af4ed9aa768cbebd406c15b53837b16df95822))
* **ci:** resolve pre-existing CI failures across pre-commit and code-quality workflows ([5f9e05c](https://github.com/paruff/fawkes/commit/5f9e05c13228d2d3fc367895973f867f7928f741)), closes [#1442](https://github.com/paruff/fawkes/issues/1442)
* **ci:** resolve systemic CI failures across dependabot PRs ([f7f5cf9](https://github.com/paruff/fawkes/commit/f7f5cf94cea2e3260fbb9b4b24bdb64a757985cc))
* **ci:** resolve systemic CI failures across dependabot PRs ([#1481](https://github.com/paruff/fawkes/issues/1481)-[#1490](https://github.com/paruff/fawkes/issues/1490)) ([a2339be](https://github.com/paruff/fawkes/commit/a2339befcec156c2cc373c3b2c9260c319854c7b))
* **ci:** restore contents/actions permissions to main-ci-guard job ([7d45d6d](https://github.com/paruff/fawkes/commit/7d45d6dadf80bbd8bca825753350c1c999757f71))
* **ci:** restore contents/actions permissions to main-ci-guard job ([9bd8876](https://github.com/paruff/fawkes/commit/9bd8876d53d71c050676b16da0a6b562a20f0bc8))
* **ci:** restore local reusable-security-scanning.yml ([be97315](https://github.com/paruff/fawkes/commit/be97315ef31c5c32de7dd67c8169b41f5d060a0c))
* **ci:** restore local reusable-security-scanning.yml ([641f164](https://github.com/paruff/fawkes/commit/641f1644bd77a60ce259519eb7f3c3cae0bd578e))
* **ci:** route GitOps updates through PRs; patch smart-alerting CVEs ([#1801](https://github.com/paruff/fawkes/issues/1801)) ([57282ad](https://github.com/paruff/fawkes/commit/57282ade6749622a5bdf9e72c1c3e8ba4324b8ee))
* **ci:** scope pre-commit language and terraform checks ([0ce483b](https://github.com/paruff/fawkes/commit/0ce483b8cc82b81077967bc2eed621d160d07936))
* **ci:** setup-trivy version needs v-prefixed GitHub release tag ([e841ba2](https://github.com/paruff/fawkes/commit/e841ba2608f53f714dd68d38a424963de2b8b66d))
* **ci:** stabilize PR workflows and pin trivy action ([3c208f4](https://github.com/paruff/fawkes/commit/3c208f42be41a8eb522ca4614dda3abee2a9bf8b))
* **ci:** standardize Go toolchain to 1.26 across all workflows ([e7e5117](https://github.com/paruff/fawkes/commit/e7e511790ac3b5417e02d4882ab6b0f41a118282))
* **ci:** stop opencode workflow self-retriggering ([05a682f](https://github.com/paruff/fawkes/commit/05a682f789639a87e6391999af57f9c364bafde1))
* **ci:** stop opencode workflow self-retriggering on its own comments ([251a325](https://github.com/paruff/fawkes/commit/251a32529706f9d011f13cb3cd1d401a88278f6a))
* **ci:** swap paid nemotron-3-ultra for free nvidia qwen3 coder ([e517d54](https://github.com/paruff/fawkes/commit/e517d54da6bd33dfdc3e9046dbd86ffbcdb4e812))
* **ci:** tag pushed images by immutable SHA, not floating :latest ([#1783](https://github.com/paruff/fawkes/issues/1783)) ([babab5e](https://github.com/paruff/fawkes/commit/babab5e7b4a0d0564e741f12baf5501b38a16ba1))
* **ci:** Trivy SARIF debug output; feat(bdd): smart-alerting.feature steps ([#1787](https://github.com/paruff/fawkes/issues/1787)) ([2b9ede7](https://github.com/paruff/fawkes/commit/2b9ede7b547bb775d6c337f850116c3a963299fc))
* **ci:** tune pre-commit config, ruff rules, and workflow splitting ([8aa08c4](https://github.com/paruff/fawkes/commit/8aa08c4201846b09c83ab9f9e2f7b88fb2ff4c5f))
* Dependencies already patched; alerts should close. ([#1676](https://github.com/paruff/fawkes/issues/1676)) ([7850715](https://github.com/paruff/fawkes/commit/78507153d29e3d3713f6f2669eb454d244db793b))
* **deps:** add safe npm overrides for design-system vulns ([#1714](https://github.com/paruff/fawkes/issues/1714)) ([45aa393](https://github.com/paruff/fawkes/commit/45aa39333b3fd94adc3b75b70e31b7e5b646f4fd))
* **deps:** bump postcss to 8.5.28 for three CVEs ([#1718](https://github.com/paruff/fawkes/issues/1718)) ([46416a7](https://github.com/paruff/fawkes/commit/46416a70a0eec2dd1f5dbd352ec68bd2a0830742))
* **deps:** pin all Python dependencies to exact versions (==) ([e448dcd](https://github.com/paruff/fawkes/commit/e448dcd654a5b3b5fea82bdf52a22621aaa8aa36))
* **deps:** pin all Python dependencies to exact versions (==) — ADR-034 ([a5c5aa1](https://github.com/paruff/fawkes/commit/a5c5aa1b765ba02e81762a9dd14a40572a291f42))
* **deps:** upgrade google.golang.org/api to v0.285.0 for grpc compat ([c1f4269](https://github.com/paruff/fawkes/commit/c1f426958dc903b94c72a1d3c3589b5fe1e45119))
* **deps:** upgrade google.golang.org/api to v0.285.0 for grpc v1.79.3+ compat ([2eaa4b3](https://github.com/paruff/fawkes/commit/2eaa4b368ab2f40bbc82908d97bac74f29a6940c))
* **deps:** upgrade storybook to 8 and vite to patched 6.4.3 ([#1717](https://github.com/paruff/fawkes/issues/1717)) ([fdca077](https://github.com/paruff/fawkes/commit/fdca077310b0744a3ef86737feb63c6419a197b7))
* **design-system:** bump npm overrides to close 13 Dependabot alerts ([9ca0478](https://github.com/paruff/fawkes/commit/9ca047802e20200813e8277272fd209bedef75ee))
* **design-system:** bump npm overrides to close 13 Dependabot alerts ([60e0c2d](https://github.com/paruff/fawkes/commit/60e0c2d1637817b3b47b3063edc4636fe4068715))
* **design-system:** bump npm overrides to close 13 Dependabot alerts ([704c25f](https://github.com/paruff/fawkes/commit/704c25fdc16f81c585cca6ac8b2ac4ab83317863))
* **design-system:** refine npm override bump (smaller diff, minimal floors) ([0e08b74](https://github.com/paruff/fawkes/commit/0e08b74f92ac1f78e2f0c485a11688de44e9894a))
* **design-system:** resolve accessibility CI failures ([b828202](https://github.com/paruff/fawkes/commit/b828202eaf18f20d86df47a9ff9313f3f3c1d623))
* disable noisy terraform_standard_module_structure TFLint rule ([683c77b](https://github.com/paruff/fawkes/commit/683c77bad9af8fb8dfa7b473e5e0f83015a993f3))
* **dora-metrics:** add tests/__init__.py to fix CI test collection ([fc34879](https://github.com/paruff/fawkes/commit/fc34879c01ccad30d185b9dbf217aa218ecc3f35))
* **dora-metrics:** fix Dockerfile layout and asyncio scrape crash ([77a20e7](https://github.com/paruff/fawkes/commit/77a20e7faf43be253d79a66235682dcb65439d51))
* **dora-metrics:** fix Dockerfile layout bug and asyncio scrape crash (found via live cluster test) ([e875568](https://github.com/paruff/fawkes/commit/e8755686a2e4e03c0d1a156115764dab91369b17))
* **dora-metrics:** resolve Trivy scan failures blocking Build & Push on main ([84c784a](https://github.com/paruff/fawkes/commit/84c784a42b8e562cb2abb1b9579e8cd212c59af1))
* **dora-metrics:** resolve Trivy scan failures blocking Build & Push on main ([fa94a80](https://github.com/paruff/fawkes/commit/fa94a80c635c039f88c049c51f845d3098aaab55))
* eliminate JS-context XSS sink in nasa-tlx page ([7782c2f](https://github.com/paruff/fawkes/commit/7782c2f7340dcd4e7a1aab067977cad0054eb820))
* **extensions:** repair data-quality kustomization and ArgoCD path ([#1699](https://github.com/paruff/fawkes/issues/1699)) ([c1bd146](https://github.com/paruff/fawkes/commit/c1bd1461c2875607334168addd680e459e8f1434))
* Fixed all Dependabot alerts via dependency bumps + overrides ([#1657](https://github.com/paruff/fawkes/issues/1657)) ([7f6e573](https://github.com/paruff/fawkes/commit/7f6e57332665ba1d8079a6d71e46b07028de4ae3))
* Fixed sealed-secrets ArgoCD app: OCI source, v2.19.3 ([#1653](https://github.com/paruff/fawkes/issues/1653)) ([9d57a13](https://github.com/paruff/fawkes/commit/9d57a138e039767fbe16662821776037591c14a5))
* **gitops:** exclude devlake from ApplicationSet auto-discovery ([#1814](https://github.com/paruff/fawkes/issues/1814)) ([7e1d8b9](https://github.com/paruff/fawkes/commit/7e1d8b90753e0fceb7b83e23d3ad7d8122d99843))
* **gitops:** exclude golden-path apps from ApplicationSet auto-discovery ([#1767](https://github.com/paruff/fawkes/issues/1767)) ([7b35e09](https://github.com/paruff/fawkes/commit/7b35e097e2151464050ddc10431ededfd1781d77))
* **gitops:** make ApplicationSet exclude list exhaustive (29 collisions found) ([#1818](https://github.com/paruff/fawkes/issues/1818)) ([d18a289](https://github.com/paruff/fawkes/commit/d18a289222aaa924dc75b013088a47e1e1657791))
* **gitops:** update pre-commit template for repo compatibility ([24b2740](https://github.com/paruff/fawkes/commit/24b2740b056373c74a7d08523486dbb4c3802374))
* **golden-path:** fix 4 bugs found live-testing the new plane scripts ([#1781](https://github.com/paruff/fawkes/issues/1781)) ([74095ff](https://github.com/paruff/fawkes/commit/74095ffced8f087d6c8c5b0fb1bad8d64f8f9d85))
* **infra:** add node_provisioning_profile to azure/aks module ([4ab7fb5](https://github.com/paruff/fawkes/commit/4ab7fb55fd156c26e6efaa2a3405f0a06a6e413b))
* **infra:** add node_provisioning_profile to azure/kubernetes-cluster module ([ef4f952](https://github.com/paruff/fawkes/commit/ef4f952ee8c5eab332cb4b30ae6c061b1633e900))
* **infra:** add node_provisioning_profile to azure/kubernetes-cluster module ([2ba730e](https://github.com/paruff/fawkes/commit/2ba730ead5087d3ef1f79c3449da755ea660c0e9))
* **infra:** pin azurerm provider below v5 in aks module ([3d58d3d](https://github.com/paruff/fawkes/commit/3d58d3d5f9357feff24c1ffd205a762e75eea6ec))
* **infra:** pin azurerm provider below v5 in aks module ([8feeeca](https://github.com/paruff/fawkes/commit/8feeeca603f2002f28c3b90934de1eefe9a99b7f))
* **infra:** pin azurerm provider version and fix vnet module for v5 ([b01da8e](https://github.com/paruff/fawkes/commit/b01da8e86643163d9fcc38b9ff44cf9876b11949))
* **infra:** remove hardcoded storageClass: standard, fix ArgoCD namespace watch ([#1759](https://github.com/paruff/fawkes/issues/1759)) ([37b6bce](https://github.com/paruff/fawkes/commit/37b6bce327b085f432d2dff4ffe6d5197011cf08))
* **infra:** remove unrestricted SSH ingress defaults from AWS security groups ([#1650](https://github.com/paruff/fawkes/issues/1650)) ([29774ef](https://github.com/paruff/fawkes/commit/29774efc9ead312a488315c9b3c4a4d4bc06c134)), closes [#1588](https://github.com/paruff/fawkes/issues/1588)
* **infra:** remove wildcard source_address_prefix from azure/vnet example ([650085f](https://github.com/paruff/fawkes/commit/650085fb92d4a0ea241fbb22ac635541f0d5cc93))
* **infra:** remove wildcard source_address_prefix from azure/vnet example ([759db03](https://github.com/paruff/fawkes/commit/759db030338c6fb5250258d63502c7ba29dd9525))
* **infra:** restore azure/database and azure/vnet modules ([a4cd986](https://github.com/paruff/fawkes/commit/a4cd986071c0e87de978478ab27c91852777df90))
* **infra:** tighten insecure SG/endpoint defaults in unused AWS modules ([41992d8](https://github.com/paruff/fawkes/commit/41992d8a86ae6533f14b2b44c58188662f372a00))
* **infra:** tighten insecure SG/endpoint defaults in unused AWS modules ([54b1302](https://github.com/paruff/fawkes/commit/54b13023f9895ee9856c53c7050c0b6919ab195b))
* **infra:** update Azure resources for azurerm v5.0 breaking schema changes ([2370616](https://github.com/paruff/fawkes/commit/237061625dfaaafef2a42de84da68e4f0a6e0b80))
* **infra:** update Azure resources for azurerm v5.0 breaking schema changes ([ec91f83](https://github.com/paruff/fawkes/commit/ec91f839f4562ae93f02887e0bfc5e3445270a10))
* **lint:** resolve ruff findings and apply ruff-format across services ([13db8f5](https://github.com/paruff/fawkes/commit/13db8f57a2c6e80feee76fac783f3efd59477fb8))
* **observability:** bump opensearch/otel-collector/tempo, fix deploy-blocking + test bugs ([#1741](https://github.com/paruff/fawkes/issues/1741)) ([cfb400b](https://github.com/paruff/fawkes/commit/cfb400be8d2c7c5170581b0d054e37406ad4c46b))
* **observability:** fix 3 BDD bugs, bump ingress-nginx, verify chart versions ([#1734](https://github.com/paruff/fawkes/issues/1734)) ([64ae710](https://github.com/paruff/fawkes/commit/64ae710ba886f6b6577f9811a2d81bbcd91de2f1))
* **pipeline:** bump all CNPG Postgres clusters to 17.11, fix segfaulting 16.4 ([#1746](https://github.com/paruff/fawkes/issues/1746)) ([7edfc07](https://github.com/paruff/fawkes/commit/7edfc07dc4895d80aff4eedb74114745897255b4))
* **pipeline:** fix Jenkins deploy-blocking bugs, CNPG managed.services API break ([#1744](https://github.com/paruff/fawkes/issues/1744)) ([ce89f16](https://github.com/paruff/fawkes/commit/ce89f1666fc69f0e65a4c366221bb80d580c9f4e))
* restrict CORS wildcard origins and add root CODEOWNERS ([968b271](https://github.com/paruff/fawkes/commit/968b2711777b0595ca25faae3a8b2ac69ae9b19c))
* restrict CORS wildcard origins and add root CODEOWNERS ([5cd11ac](https://github.com/paruff/fawkes/commit/5cd11ac5c9c4b65297bb4197d4add172b3a10d6e))
* **security:** add missing writable /tmp to readOnlyRootFilesystem containers ([#1728](https://github.com/paruff/fawkes/issues/1728)) ([9565eb0](https://github.com/paruff/fawkes/commit/9565eb0f54622e741f5ff72d778f1fd0fc0a6203))
* **security:** add network_rules default-deny to Azure storage accounts ([8da3fa2](https://github.com/paruff/fawkes/commit/8da3fa265b44eb52fb040d7ee22b11511b0e4391))
* **security:** add network_rules default-deny to Azure storage accounts ([78cfb6b](https://github.com/paruff/fawkes/commit/78cfb6bf82f7a52473965976e2bae66df6f11cc8))
* **security:** add signature verification to friction-bot slash commands ([#1720](https://github.com/paruff/fawkes/issues/1720)) ([c233e9f](https://github.com/paruff/fawkes/commit/c233e9f593997d7997a5795ecbb7671249f3d2ce))
* **security:** escape reflected survey token to close XSS ([#1649](https://github.com/paruff/fawkes/issues/1649)) ([82ae0ba](https://github.com/paruff/fawkes/commit/82ae0ba657f8849d2b58adfd464113a14114927f))
* **security:** harden GKE/AKS/EKS Terraform modules ([#1587](https://github.com/paruff/fawkes/issues/1587)) ([cb6fa69](https://github.com/paruff/fawkes/commit/cb6fa699c9fe5e0e4d9157124f60dfc601109642))
* **security:** harden securityContext on extensions workloads ([#1686](https://github.com/paruff/fawkes/issues/1686)) ([941a833](https://github.com/paruff/fawkes/commit/941a83373fda68e041cfb8777f0b40d51c16686d))
* **security:** narrow RBAC secrets over-grants in Vault and DataHub ClusterRoles ([ae1453e](https://github.com/paruff/fawkes/commit/ae1453ec279a261621839cf28d6bcfdd505894ce))
* **security:** narrow RBAC secrets over-grants in Vault and DataHub ClusterRoles ([4a81f1a](https://github.com/paruff/fawkes/commit/4a81f1a5903f96406dd1ff67b7e21535cf3c6e5d))
* **security:** read-only rootfs for plausible containers ([#1707](https://github.com/paruff/fawkes/issues/1707)) ([b10400f](https://github.com/paruff/fawkes/commit/b10400f0199adc4ae53a140329ab5b6fd9219746))
* **security:** read-only rootfs for unleash containers ([#1708](https://github.com/paruff/fawkes/issues/1708)) ([e47dc64](https://github.com/paruff/fawkes/commit/e47dc6456f3ec41ded22b97f82728a10e621fb21))
* **security:** read-only rootfs for vsm-service deployment ([#1703](https://github.com/paruff/fawkes/issues/1703)) ([dc23cb1](https://github.com/paruff/fawkes/commit/dc23cb1535c18f33783f7edfe70de9ae98fb03eb))
* **security:** remove committed Harbor DB password from ConfigMaps ([cfd4562](https://github.com/paruff/fawkes/commit/cfd456271bdd85c310115ab7fc783fed55bd850e))
* **security:** resolve 3 critical CVEs ([26a381c](https://github.com/paruff/fawkes/commit/26a381c3617085ecbbbaceedb54a5436cca033b2))
* **security:** resolve 3 critical CVEs — Trivy, Handlebars, gRPC-Go ([62cf214](https://github.com/paruff/fawkes/commit/62cf2143c70b1f1bca2b1fa4cbcf8caf3c9af14f))
* **security:** resolve 4 of 5 open Dependabot npm alerts in design-system ([#1757](https://github.com/paruff/fawkes/issues/1757)) ([b2dad85](https://github.com/paruff/fawkes/commit/b2dad850e40e5d8c5937d0249570e738c1e01994))
* **security:** resolve the actual Trivy CVE blocking the golden path ([#1789](https://github.com/paruff/fawkes/issues/1789)) ([caf8ba4](https://github.com/paruff/fawkes/commit/caf8ba4588ef859140fbc0b89ab38bdb8ed255bd))
* **security:** run mcp-k8s-server and Dockerfile.secure as non-root ([#1685](https://github.com/paruff/fawkes/issues/1685)) ([feaaa61](https://github.com/paruff/fawkes/commit/feaaa614685fd4def81cfb658dced435406bf1c5))
* **security:** scope Spring Boot actuator exposure ([#1683](https://github.com/paruff/fawkes/issues/1683)) ([7a0b4cf](https://github.com/paruff/fawkes/commit/7a0b4cfa086f2441a183dd3d371f757a3c5ee8f0))
* **security:** stop leaking exception text in HTTP responses ([#1688](https://github.com/paruff/fawkes/issues/1688)) ([016c935](https://github.com/paruff/fawkes/commit/016c93532752dcb4a629f9dff9d125812d15a591))
* **security:** unblock tracer-bullet's CI Trivy gate ([#1727](https://github.com/paruff/fawkes/issues/1727)) ([aedd800](https://github.com/paruff/fawkes/commit/aedd800af66775bf994b518bb25c29095eced5ca))
* **smart-alerting:** add auth (AUD-2) and fix a service-breaking import bug ([#1753](https://github.com/paruff/fawkes/issues/1753)) ([2702b65](https://github.com/paruff/fawkes/commit/2702b659c2212faa8f18d02660857d4b2e96d214))
* **sonarqube:** unblock deploy - dev-mode secrets, required chart fields ([#1816](https://github.com/paruff/fawkes/issues/1816)) ([06fc208](https://github.com/paruff/fawkes/commit/06fc208c83ec04f42fb0695621231d88f7ab59ed))
* stop reflecting nasa-tlx query params through server-rendered HTML ([a518b3d](https://github.com/paruff/fawkes/commit/a518b3df5fcd71fd1dbe52003c31dfea405631f0))
* **tekton:** exclude from ApplicationSet collision, move core to fawkes namespace ([#1811](https://github.com/paruff/fawkes/issues/1811)) ([0c6abc5](https://github.com/paruff/fawkes/commit/0c6abc5cf4a46cd7553fa58bf69de4ca58a1038b))
* **terraform:** activate Azure Blob remote state backend for infra/azure ([#1755](https://github.com/paruff/fawkes/issues/1755)) ([8138d4b](https://github.com/paruff/fawkes/commit/8138d4b8b408bbf6d86fa921206fbceac9446302))
* **terraform:** default EKS endpoint_public_access to false ([#1697](https://github.com/paruff/fawkes/issues/1697)) ([5356bd0](https://github.com/paruff/fawkes/commit/5356bd0b38caaa8d8ffbc3f76595873a93d8fb5d))
* **terraform:** default SNS topic encryption to AWS-managed key ([#1710](https://github.com/paruff/fawkes/issues/1710)) ([034a40e](https://github.com/paruff/fawkes/commit/034a40eea084bb6fbe42e966bec40c4fba8675c5))
* **terraform:** default VPC public IPs and DB firewall to private ([#1681](https://github.com/paruff/fawkes/issues/1681)) ([422b14c](https://github.com/paruff/fawkes/commit/422b14c5fbe465777010180827546e38bf9bf163))
* **terraform:** reject postgres firewall rules without public access ([#1701](https://github.com/paruff/fawkes/issues/1701)) ([15dbed0](https://github.com/paruff/fawkes/commit/15dbed0412ee7f7c6c9d37fbec153cc1395560b1))
* **terraform:** require authorized IP ranges for AKS API server ([#1712](https://github.com/paruff/fawkes/issues/1712)) ([23a7e3e](https://github.com/paruff/fawkes/commit/23a7e3eb5951c8d99381c8e21fa8862150aed330))
* **terraform:** require explicit kms_key_arn in the unused aws/eks module ([#1739](https://github.com/paruff/fawkes/issues/1739)) ([413fbbc](https://github.com/paruff/fawkes/commit/413fbbc4a3e59019789e3ec6d3812efb2dfac978))
* **terraform:** stop overriding EKS module's safe encryption default ([#1730](https://github.com/paruff/fawkes/issues/1730)) ([20af291](https://github.com/paruff/fawkes/commit/20af291f60143d2971a7e1198d4caf48ed53e7b0))
* **terraform:** sync lock and document EKS node SG egress decision ([#1706](https://github.com/paruff/fawkes/issues/1706)) ([002f91f](https://github.com/paruff/fawkes/commit/002f91fcedab9d2f0e3b301858132569531dd8f2))
* **test:** add securityContext to azure-storage-test fixture pods ([824c92b](https://github.com/paruff/fawkes/commit/824c92b4e5211b5c24f00925e41d126f923a1c1f))
* **test:** add securityContext to azure-storage-test fixture pods ([90fe4e1](https://github.com/paruff/fawkes/commit/90fe4e18b39373682b4938dc764b19a5d3205756))
* **test:** register missing pytest-bdd markers, fix doubled feature path ([#1732](https://github.com/paruff/fawkes/issues/1732)) ([7bb6bb9](https://github.com/paruff/fawkes/commit/7bb6bb9a0dafee54fe5b0bc130aa6aa40896e417))
* **tracer-bullet:** wire IRSA role via envsubst, mount SA token ([#1631](https://github.com/paruff/fawkes/issues/1631)) ([8ca840e](https://github.com/paruff/fawkes/commit/8ca840e02d193ef90ba1eb3eb26cb4cf385203e8))
* update audit summaries, test strategy docs, and formatting ([6b95e81](https://github.com/paruff/fawkes/commit/6b95e81e4c60390d9dd4d1f836ec3f454c39eb1c))
* **workflows:** replace ternary operators in reusable-accessibility.yml ([4a27967](https://github.com/paruff/fawkes/commit/4a27967c4b1713c55edb7c2e6252186f5e8cb467))


### Docs

* add build report for design-system npm override bump ([28725c6](https://github.com/paruff/fawkes/commit/28725c6cc825b2ffe2b6352b769284e53c7e3be3))
* add build report for securityContext hardening ([#1583](https://github.com/paruff/fawkes/issues/1583)) ([01ad26d](https://github.com/paruff/fawkes/commit/01ad26df5b867258750d336dcbebf4540d951805))
* add build report for securityContext hardening ([#1584](https://github.com/paruff/fawkes/issues/1584)) ([bd43800](https://github.com/paruff/fawkes/commit/bd438004fd8e736b59c51f2a2d6f278013edc0ad))
* add CI pipeline docs and reusable workflows ([5caaab6](https://github.com/paruff/fawkes/commit/5caaab6b6b90cdfe3549dd010d09c8bc2e27af4d))
* add golden path verification planes reference ([#1774](https://github.com/paruff/fawkes/issues/1774)) ([1b303a6](https://github.com/paruff/fawkes/commit/1b303a6816d9c3a5b65dbd4b3842f0478c5d1a22))
* **agents:** make test-first explicit, add tdd-workflow skill ([f2d5cf5](https://github.com/paruff/fawkes/commit/f2d5cf5cb7d8cc75bdbb2a8093ec133408d83462))
* **agents:** make test-first explicit, add tdd-workflow skill ([45f0572](https://github.com/paruff/fawkes/commit/45f0572908f1d5ed55dff59828ada7aedc3a361b))
* **agents:** tighten commit-format rule, add opencode skill ([64caeb2](https://github.com/paruff/fawkes/commit/64caeb2d8236e678b47ac7536dc1eb486e5d3d6a))
* **agents:** tighten commit-format rule, add opencode skill ([dae2279](https://github.com/paruff/fawkes/commit/dae22790b169fe78ade7a8fbe9f05afd10a8de8c))
* align AGENTS.md and research docs with DORA/SPACE source material ([2c42fc1](https://github.com/paruff/fawkes/commit/2c42fc18cc00c20bff81534c4357493f3a5d5f67))
* align AGENTS.md and research docs with DORA/SPACE source material ([50a492b](https://github.com/paruff/fawkes/commit/50a492b3cbd91b33ee23faa98f6fd564fa953ba5))
* apply markdownlint formatting fixes ([269b519](https://github.com/paruff/fawkes/commit/269b5191a3a0cc56844bcf38a87b22dd345336c5))
* archive OBE implementation-notes/plan/validation docs ([f08cb8e](https://github.com/paruff/fawkes/commit/f08cb8e714798498f7144dfb6c2447f8334e3026))
* **backlog:** add Jenkins-to-Tekton migration epic, Phase 1 ([#1662](https://github.com/paruff/fawkes/issues/1662)) ([bdff074](https://github.com/paruff/fawkes/commit/bdff074571db3da2d4913d5d6568e56806c2acd4))
* **backlog:** fix orphan anchor and track flagged follow-ups ([#1696](https://github.com/paruff/fawkes/issues/1696)) ([583d63a](https://github.com/paruff/fawkes/commit/583d63a34633d97cb022dd8450aa8f499854a484))
* **backlog:** mark 7 completed Wave 0 issues as done ([#1658](https://github.com/paruff/fawkes/issues/1658)) ([b4b8086](https://github.com/paruff/fawkes/commit/b4b80860c2f440c627b653e0f80a8417c410a0c5))
* **backlog:** mark resolved follow-up [#1692](https://github.com/paruff/fawkes/issues/1692) in flagged table ([#1704](https://github.com/paruff/fawkes/issues/1704)) ([227d395](https://github.com/paruff/fawkes/commit/227d3953f366efa12adbc60e83e113a812533daa))
* consolidate docs/ directory (archive OBE docs, fix broken links, ADR status drift) ([3df2eba](https://github.com/paruff/fawkes/commit/3df2ebab76c9ca6c4c6bc95a2bc2631984408901))
* correct BACKLOG and DEPLOYMENT_STRATEGY against live state ([#1761](https://github.com/paruff/fawkes/issues/1761)) ([b5e0f2b](https://github.com/paruff/fawkes/commit/b5e0f2bf7a982f5d02e3e4ca618ef68970473397))
* correct DEPLOYMENT_STRATEGY.md gaps table against verified reality ([#1724](https://github.com/paruff/fawkes/issues/1724)) ([a92c4d4](https://github.com/paruff/fawkes/commit/a92c4d4e3f9ecfe461eecb7b6f2beb586f694f59))
* delete zero-reference duplicate/OBE docs ([c4e39f9](https://github.com/paruff/fawkes/commit/c4e39f92a73903c2eb751b328e10a5eecbf63746))
* document never-swallow-exceptions principle in coding standards ([86d23fb](https://github.com/paruff/fawkes/commit/86d23fb5f08aaf2fffcf5e5ec992e4469c4ca3a7))
* document never-swallow-exceptions principle in coding standards ([04a5e36](https://github.com/paruff/fawkes/commit/04a5e3645e843b4dfae3eed9e6636afb89c5bf3e))
* expand golden path planes with security/resources/devex scope ([#1780](https://github.com/paruff/fawkes/issues/1780)) ([55b8c9e](https://github.com/paruff/fawkes/commit/55b8c9e1be668bd55f1c85d537511142d3b948fe))
* fix GOVERNANCE.md typo and 3 stale ADR status fields ([56b4bc7](https://github.com/paruff/fawkes/commit/56b4bc79a22766fafa33da39da288e62b1fa1499))
* flag stalled CAB formation and snapshot-only ci-pipeline-status ([55163b1](https://github.com/paruff/fawkes/commit/55163b10dcf750f207f824a4191649281c7d0ff4))
* lean AGENTS.md with behavioral guidelines, expand .claudeignore ([1872d91](https://github.com/paruff/fawkes/commit/1872d91d1018728c738b0b0e0deef35432158b2b))
* lean AGENTS.md with behavioral guidelines, expand .claudeignore ([225ec0e](https://github.com/paruff/fawkes/commit/225ec0ea0bfc298024cda0e58d5505ce1a765cff))
* mark dojo repo spin-out complete in ROADMAP ([0a0bb8c](https://github.com/paruff/fawkes/commit/0a0bb8c68ef9422d830af94d15a9702e3ba9787f))
* mark dojo repo spin-out complete in ROADMAP ([2f5847a](https://github.com/paruff/fawkes/commit/2f5847a39e384c83debcb8426d1522481c623e9c))
* move dojo curriculum to uFawkesDojo repo ([a120a17](https://github.com/paruff/fawkes/commit/a120a17a00787ff217c81aa2f3c427ffc44d1bf0))
* move dojo curriculum to uFawkesDojo repo ([596955b](https://github.com/paruff/fawkes/commit/596955bf066334b48492df5d23901cf11bd4d92a))
* point README and catalog-info at uFawkesDojo repo ([26d93c0](https://github.com/paruff/fawkes/commit/26d93c0899bd23e29223bc6058d42d1cd1ac7c99))
* point README and catalog-info at uFawkesDojo repo ([0d56c82](https://github.com/paruff/fawkes/commit/0d56c8252d507c02f7d02fadff04eb45159cbd1d))
* refresh BACKLOG and DEPLOYMENT_STRATEGY with Phase 3 fixes ([#1799](https://github.com/paruff/fawkes/issues/1799)) ([33ac3ba](https://github.com/paruff/fawkes/commit/33ac3ba3a60aed4204f25cb981fa89a0be55fc25))
* remove 44 dead links to now-archived implementation-notes/plan ([f01502d](https://github.com/paruff/fawkes/commit/f01502d29325efb515e181d55ec819c090922e6d))
* **superpowers:** add securityContext hardening design for issue [#1583](https://github.com/paruff/fawkes/issues/1583) ([1843af1](https://github.com/paruff/fawkes/commit/1843af1c2cc325c178804d44ce581d5f6ebdc7d2))
* **superpowers:** add securityContext hardening design for issue [#1584](https://github.com/paruff/fawkes/issues/1584) ([4b109dc](https://github.com/paruff/fawkes/commit/4b109dcc4bde2f7fe4b3d0ac3012bae0e561c3b0))


### Changed

* **postgresql:** consolidate 11 single-tenant CNPG Clusters into one shared cluster ([#1749](https://github.com/paruff/fawkes/issues/1749)) ([c879cbf](https://github.com/paruff/fawkes/commit/c879cbf24b4b812bf36f9b95fdf1449c2131acea))


### Chores

* add .claudeignore and CLAUDE.md to workspace ([3dc07ba](https://github.com/paruff/fawkes/commit/3dc07bacdaa25f96ad47ee54dbf0395a5924340b))
* add platform skills to .agents/skills ([78b5441](https://github.com/paruff/fawkes/commit/78b54416656168782b3ddd0f4f53b0ced74f2e11))
* bump pre-commit hooks to latest, move Python to 3.13 ([790635e](https://github.com/paruff/fawkes/commit/790635e8e8279fc8e838bf906ea0639abfc054fe))
* **ci:** add OpenCode GitHub Actions workflow ([4ecf2f8](https://github.com/paruff/fawkes/commit/4ecf2f8d44ed685e6f88b6aae3cd546cf8b19794))
* **ci:** add OpenCode GitHub Actions workflow ([5125f4a](https://github.com/paruff/fawkes/commit/5125f4a6c5f48282d4a1b3ad912dca24d5ad8448))
* **ci:** bump pinned tool versions to latest stable (2026-08) ([fdb9fec](https://github.com/paruff/fawkes/commit/fdb9fec1d99b7594ee4a7b48536490394144104a))
* **ci:** bump pinned tool versions to latest stable (2026-08) ([accbca9](https://github.com/paruff/fawkes/commit/accbca95dd6a9d5516dc69c1b8f3a0d6f5780c9a))
* **ci:** pin all third-party actions to commit SHA (deterministic builds, part 2/3) ([3a213c4](https://github.com/paruff/fawkes/commit/3a213c479ae055df1639bf7096947e61207d8de8))
* **ci:** pin all third-party actions to commit SHA (deterministic builds, part 2/3) ([fa0e7fd](https://github.com/paruff/fawkes/commit/fa0e7fd7ce2c459cfaee404ca400fc8e6c686ad1))
* **ci:** pin all tool versions to latest stable (deterministic builds, part 1/3) ([f3cf0aa](https://github.com/paruff/fawkes/commit/f3cf0aaa6c8afd2f4679b81a9dc3f3224052f890))
* **ci:** pin all tool versions to latest stable for deterministic builds ([b474142](https://github.com/paruff/fawkes/commit/b474142a95399d4d0581a31d4aa9493ecdd084b7))
* **ci:** trigger PR sync after head.sha desync ([922c11b](https://github.com/paruff/fawkes/commit/922c11b864f5c96cd6547730a7dd7abf01f14ab2))
* delete ~180 files of over-engineering ([53e2d54](https://github.com/paruff/fawkes/commit/53e2d54be5f28c04337dbeff7e280df41698aa9d))
* delete ~180 files of over-engineering across the repo ([85795c0](https://github.com/paruff/fawkes/commit/85795c0e0fb3085a566091d46c366d846b309209))
* delete infra/terraform/aks and its orphaned terratest coverage ([86fe38b](https://github.com/paruff/fawkes/commit/86fe38bcacd6aed40c0c6828bfd91425f00ee69f))
* **deps-dev:** bump bandit from 1.8.3 to 1.9.4 ([5c51b04](https://github.com/paruff/fawkes/commit/5c51b04d884c77e5b305f332801fff06423cb17b))
* **deps-dev:** bump bandit from 1.8.3 to 1.9.4 ([fdf1874](https://github.com/paruff/fawkes/commit/fdf1874582f7eac1bf55f7d6b6ae8c70ba23db22))
* **deps-dev:** bump black from 26.3.1 to 26.5.1 ([b4ac8bc](https://github.com/paruff/fawkes/commit/b4ac8bcd265f730cf9008abe47bfea4dc47ab314))
* **deps-dev:** bump black from 26.3.1 to 26.5.1 ([b7f42a8](https://github.com/paruff/fawkes/commit/b7f42a8823f5ab908debaaaf36391e3b3ac461dc))
* **deps-dev:** bump gitpython from 3.1.46 to 3.1.52 ([c3f2018](https://github.com/paruff/fawkes/commit/c3f20189047dab314f9a9572da85ba32265d8d07))
* **deps-dev:** bump gitpython from 3.1.46 to 3.1.52 ([bfa1b37](https://github.com/paruff/fawkes/commit/bfa1b375337dad25e4db21cca32d5ce6d4ea5372))
* **deps-dev:** bump gitpython from 3.1.54 to 3.1.58 ([d234eb1](https://github.com/paruff/fawkes/commit/d234eb1d44ca79f167b1405fd5c8ccce30d0a472))
* **deps-dev:** bump gitpython from 3.1.58 to 3.1.59 ([#1635](https://github.com/paruff/fawkes/issues/1635)) ([dbc2372](https://github.com/paruff/fawkes/commit/dbc2372fe27bc3dc538f4298874af4747d3b3779))
* **deps-dev:** bump gitpython from 3.1.59 to 3.1.60 ([#1669](https://github.com/paruff/fawkes/issues/1669)) ([ea9fc22](https://github.com/paruff/fawkes/commit/ea9fc2271a18ef3398d52a51c5f3c55b8d9b47c8))
* **deps-dev:** bump gitpython in the pip group across 1 directory ([639f929](https://github.com/paruff/fawkes/commit/639f929c220b173a8208c3997a16d50fa8449030))
* **deps-dev:** bump hypothesis from 6.151.9 to 6.157.0 ([a9d4d59](https://github.com/paruff/fawkes/commit/a9d4d59f922c3d3f340d71e3a7d66325642e0cae))
* **deps-dev:** bump hypothesis from 6.151.9 to 6.157.0 ([d40331e](https://github.com/paruff/fawkes/commit/d40331ef84cdb32e731e7510fa342aded69b9b01))
* **deps-dev:** bump hypothesis from 6.157.0 to 6.161.6 ([c176aba](https://github.com/paruff/fawkes/commit/c176abac697a10aab15ad7db78928cf786bd2d94))
* **deps-dev:** bump hypothesis from 6.161.6 to 6.164.0 ([658ec49](https://github.com/paruff/fawkes/commit/658ec495e1c1bd5682df644009e8f307284f9c75))
* **deps-dev:** bump hypothesis from 6.164.0 to 6.165.2 ([45a8d69](https://github.com/paruff/fawkes/commit/45a8d69ef1b46e0cdfb1d4d30a538bf689a475eb))
* **deps-dev:** bump hypothesis from 6.165.2 to 6.165.7 ([e61b71f](https://github.com/paruff/fawkes/commit/e61b71fe1a39802f0e3b14858990bf3ab258881a))
* **deps-dev:** bump hypothesis from 6.165.2 to 6.165.7 ([8811ab3](https://github.com/paruff/fawkes/commit/8811ab3bda370d20fc9ab883bc02562047fb7fe6))
* **deps-dev:** bump hypothesis from 6.165.7 to 6.165.10 ([#1638](https://github.com/paruff/fawkes/issues/1638)) ([6029d3e](https://github.com/paruff/fawkes/commit/6029d3e9e0d3b1b2509f6e01bd2bec1eae4571b6))
* **deps-dev:** bump ipython from 9.11.0 to 9.15.0 ([f5721fa](https://github.com/paruff/fawkes/commit/f5721fa640d89d9610dd11be095495d2a989248c))
* **deps-dev:** bump ipython from 9.15.0 to 9.16.0 ([d2c1563](https://github.com/paruff/fawkes/commit/d2c15637fcef05b412304b25c336dbaf11d39015))
* **deps-dev:** bump ipython from 9.16.0 to 9.16.1 ([0bf0c4d](https://github.com/paruff/fawkes/commit/0bf0c4d52f1d0b961c5ea8cd4a72bae2e0c75aa8))
* **deps-dev:** bump ipython from 9.16.1 to 9.17.0 ([#1671](https://github.com/paruff/fawkes/issues/1671)) ([0977751](https://github.com/paruff/fawkes/commit/097775115b895e4bd44f08cf03f471405db40748))
* **deps-dev:** bump kubernetes from 35.0.0 to 36.0.3 ([18b000e](https://github.com/paruff/fawkes/commit/18b000ed49ca02dd31b730fd0ff43eebcc2af64a))
* **deps-dev:** bump kubernetes from 35.0.0 to 36.0.3 ([0002fc5](https://github.com/paruff/fawkes/commit/0002fc57a01d59fade36dfd1da7159467db77bcd))
* **deps-dev:** bump markdown-it-py from 4.0.0 to 4.2.0 ([8b9fe8c](https://github.com/paruff/fawkes/commit/8b9fe8c61865cd79bc0376a5e86b002aec099672))
* **deps-dev:** bump mypy from 1.19.1 to 2.1.0 ([9e2385a](https://github.com/paruff/fawkes/commit/9e2385a05db181efe1b3156d5540db89ec9e774c))
* **deps-dev:** bump mypy from 1.19.1 to 2.1.0 ([4ea521a](https://github.com/paruff/fawkes/commit/4ea521ac239a6e8eb9bb3233fd45958486e42146))
* **deps-dev:** bump mypy from 2.1.0 to 2.3.0 ([fb8d6d2](https://github.com/paruff/fawkes/commit/fb8d6d2fb07dea1c46268765efb2327acdf92d6b))
* **deps-dev:** bump mypy from 2.3.0 to 2.3.1 ([#1636](https://github.com/paruff/fawkes/issues/1636)) ([88184d1](https://github.com/paruff/fawkes/commit/88184d1fbaf67a3658f1227e52df4f9724e9b9b2))
* **deps-dev:** bump pre-commit from 4.5.1 to 4.6.0 ([6dc5022](https://github.com/paruff/fawkes/commit/6dc5022bd5778e1591a291410bba9d57b5ab5031))
* **deps-dev:** bump pre-commit from 4.5.1 to 4.6.0 ([d04e171](https://github.com/paruff/fawkes/commit/d04e1712312e6a7fd8e486fbd3e1739c9ba56fa9))
* **deps-dev:** bump pre-commit from 4.6.0 to 4.6.1 ([8946467](https://github.com/paruff/fawkes/commit/89464678e78b7ce972b82622659b3ac7a6f27a08))
* **deps-dev:** bump pre-commit from 4.6.1 to 4.6.2 ([bf7e4e8](https://github.com/paruff/fawkes/commit/bf7e4e80d86ba4186c0f71314198e8d2a484a131))
* **deps-dev:** bump pre-commit from 4.6.1 to 4.6.2 ([a524bbf](https://github.com/paruff/fawkes/commit/a524bbf61aaaee5286a7dc87b18d6f478a3faa0e))
* **deps-dev:** bump pylint from 4.0.5 to 4.0.6 ([ab470d1](https://github.com/paruff/fawkes/commit/ab470d1bdbd7e872f598d2b626cc8c405d880622))
* **deps-dev:** bump pylint from 4.0.5 to 4.0.6 ([1f24df2](https://github.com/paruff/fawkes/commit/1f24df205af14e13d58d2c15a05d3ceb27b68c91))
* **deps-dev:** bump pylint from 4.0.6 to 4.0.7 ([09e3000](https://github.com/paruff/fawkes/commit/09e3000f202f2678176f8dbc0edd21466059b9b6))
* **deps-dev:** bump pylint from 4.0.6 to 4.0.7 ([2efd929](https://github.com/paruff/fawkes/commit/2efd9294c51150823a5bca6b0700edc3d004983e))
* **deps-dev:** bump pytest from 9.0.3 to 9.1.1 ([c58a300](https://github.com/paruff/fawkes/commit/c58a30082b36ca52fe4c5d174119aa67d4878dd7))
* **deps-dev:** bump pytest from 9.0.3 to 9.1.1 ([4b8b9d4](https://github.com/paruff/fawkes/commit/4b8b9d45533dafeae464c91ffff4fa7b1c265b8d))
* **deps-dev:** bump pytest-asyncio from 1.3.0 to 1.4.0 ([3c44cae](https://github.com/paruff/fawkes/commit/3c44caed68c9e858ef4496047142ac39c7c164ea))
* **deps-dev:** bump pytest-asyncio from 1.3.0 to 1.4.0 ([37fe0bf](https://github.com/paruff/fawkes/commit/37fe0bf5d55d54fc4d5f55df33f6731a124461ff))
* **deps-dev:** bump pytest-cov from 7.0.0 to 7.1.0 ([b9b2f6f](https://github.com/paruff/fawkes/commit/b9b2f6f3fad5ca3e22ac58b6daee8ac9523d2ae0))
* **deps-dev:** bump pytest-cov from 7.0.0 to 7.1.0 ([038c593](https://github.com/paruff/fawkes/commit/038c5936dc96b03d7379888c4adc070c26011b6f))
* **deps-dev:** bump requests from 2.33.0 to 2.34.2 ([290be0c](https://github.com/paruff/fawkes/commit/290be0ce99eb94a4cb41768015f5ce81f96cbab8))
* **deps-dev:** bump rich from 14.3.3 to 15.0.0 ([a956517](https://github.com/paruff/fawkes/commit/a9565176db8b62fbc17be5c8b6209200fb982180))
* **deps-dev:** bump ruff from 0.15.17 to 0.15.18 ([917fdde](https://github.com/paruff/fawkes/commit/917fdde44e0d61ff04d43cb1b37eeb360e191ec0))
* **deps-dev:** bump ruff from 0.15.17 to 0.15.18 ([0f4503e](https://github.com/paruff/fawkes/commit/0f4503ec5192b9fa20ea3e4f99b24bfc3a01c7a4))
* **deps-dev:** bump ruff from 0.15.18 to 0.15.22 ([f29e3ea](https://github.com/paruff/fawkes/commit/f29e3ead3d0fdda12a98eaf8cac9eecc024082f3))
* **deps-dev:** bump ruff from 0.15.22 to 0.16.0 ([438494b](https://github.com/paruff/fawkes/commit/438494b5bca88dd26c5cdafbfe89b298473e9dd7))
* **deps-dev:** bump ruff from 0.15.6 to 0.15.17 ([e0fdc8c](https://github.com/paruff/fawkes/commit/e0fdc8c81361957c9d5d62cf5c7ae668b748d993))
* **deps-dev:** bump ruff from 0.15.6 to 0.15.17 ([fe9ea2a](https://github.com/paruff/fawkes/commit/fe9ea2aba4b72256b553b371a4c4ed8709170337))
* **deps-dev:** bump ruff from 0.16.0 to 0.16.1 ([6528106](https://github.com/paruff/fawkes/commit/6528106b45a0e10f3bca0238881aa35fb3b85e4a))
* **deps-dev:** bump ruff from 0.16.1 to 0.16.3 ([de5b947](https://github.com/paruff/fawkes/commit/de5b947862165ce3cca5b47bee6928a193e428c5))
* **deps-dev:** bump ruff from 0.16.1 to 0.16.3 ([b9beeec](https://github.com/paruff/fawkes/commit/b9beeecb08efc9be280120bda9610fcdc0bf06bd))
* **deps-dev:** bump ruff from 0.16.3 to 0.16.4 ([#1637](https://github.com/paruff/fawkes/issues/1637)) ([7b04554](https://github.com/paruff/fawkes/commit/7b04554bfa489515b49bf283a0c9726f6829e560))
* **deps-dev:** bump ruff from 0.16.4 to 0.16.5 ([#1668](https://github.com/paruff/fawkes/issues/1668)) ([4badbf7](https://github.com/paruff/fawkes/commit/4badbf7201f8ff2fb1188b51bb05850b5fd9aa2d))
* **deps-dev:** bump the pip group across 1 directory with 2 updates ([d7df67e](https://github.com/paruff/fawkes/commit/d7df67ecec7db3fad2b73add78e64de1ab9d0f48))
* **deps-dev:** bump the pip group across 1 directory with 2 updates ([46a1948](https://github.com/paruff/fawkes/commit/46a19480386df87788a0f5ef95cc7f9d3f65eb5a))
* **deps-dev:** bump weaviate-client from 4.20.4 to 4.22.0 ([ce96476](https://github.com/paruff/fawkes/commit/ce9647680c05d80b8ff8b0721a40b0807d2fd1cd))
* **deps-dev:** bump weaviate-client from 4.22.0 to 4.23.0 ([1848253](https://github.com/paruff/fawkes/commit/1848253a070328a50e5b37b6f8bafe4aaf5cf871))
* **deps-dev:** bump weaviate-client from 4.22.0 to 4.23.0 ([f05d0a8](https://github.com/paruff/fawkes/commit/f05d0a8da89db2252d65329308469aab0d20bd84))
* **deps:** bump actions/cache from 5 to 6 ([35797d3](https://github.com/paruff/fawkes/commit/35797d34d554ceacf0858d6882d6bbc3329aa293))
* **deps:** bump actions/cache from 5 to 6 ([1b28249](https://github.com/paruff/fawkes/commit/1b28249b45cd56aea45f6a310b379cfd9722486c))
* **deps:** bump actions/checkout from 6 to 7 ([4f30c84](https://github.com/paruff/fawkes/commit/4f30c84dfc278ac1acaa6e2553a074f5b845e6db))
* **deps:** bump actions/checkout from 6 to 7 ([4c8e34d](https://github.com/paruff/fawkes/commit/4c8e34db4c34d3c9d00177d46709c003b86fbe3e))
* **deps:** bump actions/dependency-review-action from 4 to 5 ([e9d5207](https://github.com/paruff/fawkes/commit/e9d5207a845f2229ab1d3ff9b63d39f903abc986))
* **deps:** bump actions/dependency-review-action from 4 to 5 ([864f486](https://github.com/paruff/fawkes/commit/864f4864200174cdcfa3e6e85f33830f43d11cbf))
* **deps:** bump actions/github-script from 8 to 9 ([bbcc094](https://github.com/paruff/fawkes/commit/bbcc0940727a0699b254b715d551f565f4d3d4b9))
* **deps:** bump actions/github-script from 8 to 9 ([9f242d9](https://github.com/paruff/fawkes/commit/9f242d9e9dcc8eba225ced57fd95ae1a0248697b))
* **deps:** bump actions/github-script from 8 to 9 ([8dd47e1](https://github.com/paruff/fawkes/commit/8dd47e1eafe4be6576db3ad7e1171e82bf17b971))
* **deps:** bump actions/github-script from 8 to 9 ([5144733](https://github.com/paruff/fawkes/commit/51447339cd386557c63e5bed517685ee4a331b8b))
* **deps:** bump actions/setup-go from 6 to 7 ([7bfbdda](https://github.com/paruff/fawkes/commit/7bfbddaafb0a804a2c2709908265606cd3a0cdfa))
* **deps:** bump actions/setup-node from 6 to 7 ([f1eaa67](https://github.com/paruff/fawkes/commit/f1eaa67e7010a04921d5d3ffaec82f2d28a8219a))
* **deps:** bump actions/setup-python from 6 to 7 ([96aeb0c](https://github.com/paruff/fawkes/commit/96aeb0c47bd407266b1788f901fa5c0c785790a0))
* **deps:** bump anchore/sbom-action from 0.23.1 to 0.24.0 ([d495385](https://github.com/paruff/fawkes/commit/d495385a8be77a0fbc1239c1e00b41dde478bcf5))
* **deps:** bump anchore/sbom-action from 0.23.1 to 0.24.0 ([9175c1d](https://github.com/paruff/fawkes/commit/9175c1d854073949fbdd57b70f37454ece18cdb1))
* **deps:** bump anomalyco/opencode/github ([#1639](https://github.com/paruff/fawkes/issues/1639)) ([5a297ca](https://github.com/paruff/fawkes/commit/5a297ca60a1b4dc3e5cbbceb558336c0c4119be5))
* **deps:** bump aquasecurity/setup-trivy from 0.2.6 to 0.3.1 ([ab1702c](https://github.com/paruff/fawkes/commit/ab1702c4c1417cfc8ea59fbfac57cdf0e43fc677))
* **deps:** bump aquasecurity/setup-trivy from 0.2.6 to 0.3.1 ([6bbf970](https://github.com/paruff/fawkes/commit/6bbf97021893704f0fdfe7147b4490056e502665))
* **deps:** bump aquasecurity/trivy-action from 0.28.0 to 0.36.0 ([d98a1d8](https://github.com/paruff/fawkes/commit/d98a1d853a95459aaeb100edd234fc6657377d64))
* **deps:** bump aquasecurity/trivy-action from 0.28.0 to 0.36.0 ([0e50411](https://github.com/paruff/fawkes/commit/0e504114b19769aa894281aa2b17b5df5d66e17c))
* **deps:** bump azure/login from 2 to 3 ([7b27241](https://github.com/paruff/fawkes/commit/7b272417459c9d1670eb7a381677fbaf9912eff3))
* **deps:** bump azure/login from 2 to 3 ([399aa0a](https://github.com/paruff/fawkes/commit/399aa0a214bf9692563af675397b0e7d4dd00876))
* **deps:** bump azure/setup-helm from 4 to 5 ([5575448](https://github.com/paruff/fawkes/commit/55754485e53ce0fb93632d81a41bb27df27c41df))
* **deps:** bump azure/setup-helm from 4 to 5 ([17d13c2](https://github.com/paruff/fawkes/commit/17d13c25359d6d870e1cedb21b011ea3e829f637))
* **deps:** bump azure/setup-kubectl from 4 to 5 ([920af25](https://github.com/paruff/fawkes/commit/920af257e8a6340c89d5a5b95e679c2e61f26eb7))
* **deps:** bump azure/setup-kubectl from 4 to 5 ([68e70a4](https://github.com/paruff/fawkes/commit/68e70a4d0d47302af86a5bca6d32857fed11ef40))
* **deps:** bump docker/build-push-action from 6 to 7 ([484b3f8](https://github.com/paruff/fawkes/commit/484b3f8b356fb482dbe4008b5f0158b44e3fb4a2))
* **deps:** bump docker/build-push-action from 6 to 7 ([9000c36](https://github.com/paruff/fawkes/commit/9000c36eb7d7f83c16697b5ca15f3c4e0f11f543))
* **deps:** bump docker/login-action from 3 to 4 ([b616b5e](https://github.com/paruff/fawkes/commit/b616b5ec1bbc1ad7495ccbbf8a649a82c87577a9))
* **deps:** bump docker/login-action from 3 to 4 ([49e6eb7](https://github.com/paruff/fawkes/commit/49e6eb7a2c0d20caede98b4019bdebd10690a94d))
* **deps:** bump docker/metadata-action from 5 to 6 ([553f43b](https://github.com/paruff/fawkes/commit/553f43ba72309e4dface12bca85e6b532600b82c))
* **deps:** bump docker/metadata-action from 5 to 6 ([d2bb57f](https://github.com/paruff/fawkes/commit/d2bb57f014e436794dd9c90340c05b78c2a7d4a9))
* **deps:** bump docker/setup-buildx-action from 3 to 4 ([7bc3e31](https://github.com/paruff/fawkes/commit/7bc3e3161ab67bce87185bb4c2185f4ef47fb3c0))
* **deps:** bump docker/setup-buildx-action from 3 to 4 ([5b14771](https://github.com/paruff/fawkes/commit/5b147715dbea9aa0cf111bf102edeae65e1d410b))
* **deps:** bump docker/setup-buildx-action from 4.2.0 to 4.3.0 ([#1640](https://github.com/paruff/fawkes/issues/1640)) ([03fe42c](https://github.com/paruff/fawkes/commit/03fe42c06e5609947ed6c7202cf6e9ddb80f50ca))
* **deps:** bump google.golang.org/grpc ([#1673](https://github.com/paruff/fawkes/issues/1673)) ([34ed8a5](https://github.com/paruff/fawkes/commit/34ed8a549b8db6806727f02f85e4e4b0dbf0697c))
* **deps:** bump hashicorp/aws from 6.49.0 to 6.50.0 in /infra/aws ([a95bd67](https://github.com/paruff/fawkes/commit/a95bd671fcca50fcc71b285a1f7957e1cbd8468d))
* **deps:** bump hashicorp/aws from 6.49.0 to 6.50.0 in /infra/aws ([83cd185](https://github.com/paruff/fawkes/commit/83cd18538b5e6d702b83a2c60d6fb395f1ca9f8d))
* **deps:** bump hashicorp/aws from 6.50.0 to 6.51.0 in /infra/aws ([227fa28](https://github.com/paruff/fawkes/commit/227fa28e5a6475ae1812f1f747a8624f53f6f115))
* **deps:** bump hashicorp/aws from 6.50.0 to 6.51.0 in /infra/aws ([af554eb](https://github.com/paruff/fawkes/commit/af554eb273f37e817e7186113075c7d624504f69))
* **deps:** bump hashicorp/aws from 6.57.1 to 6.58.0 in /infra/aws ([03f8f18](https://github.com/paruff/fawkes/commit/03f8f188431ff20386a40e86e6dd57fb51230b68))
* **deps:** bump hashicorp/azurerm from 4.64.0 to 4.77.0 in /infra/azure ([32ff99c](https://github.com/paruff/fawkes/commit/32ff99c5b0eb0c0ab6023117e04340541f91d29d))
* **deps:** bump hashicorp/azurerm from 4.77.0 to 4.78.0 in /infra/azure ([011a56f](https://github.com/paruff/fawkes/commit/011a56f50908614eac8aa889040ae8efd0ed8601))
* **deps:** bump hashicorp/azurerm from 4.78.0 to 4.81.0 in /infra/azure ([f3db4ce](https://github.com/paruff/fawkes/commit/f3db4cef6609781ac79788abb97c975d19c2f442))
* **deps:** bump hashicorp/azurerm from 4.81.0 to 5.0.1 in /infra/azure ([c0773a9](https://github.com/paruff/fawkes/commit/c0773a95aa344193c33a1a8022194f066163b0b1))
* **deps:** bump hashicorp/azurerm from 5.0.1 to 5.1.0 in /infra/azure ([5a8c0d3](https://github.com/paruff/fawkes/commit/5a8c0d35cb707ebe220895240a32fb03933b41a9))
* **deps:** bump hashicorp/azurerm from 5.0.1 to 5.1.0 in /infra/azure ([9b4b8be](https://github.com/paruff/fawkes/commit/9b4b8be8d8d1917ef4a015631f08f48d9d60b865))
* **deps:** bump hashicorp/azurerm from 5.1.0 to 5.2.0 in /infra/azure ([#1634](https://github.com/paruff/fawkes/issues/1634)) ([e7fade9](https://github.com/paruff/fawkes/commit/e7fade990d37b002b4718017e1426775fde42f87))
* **deps:** bump hashicorp/azurerm from 5.2.0 to 5.3.0 in /infra/azure ([#1667](https://github.com/paruff/fawkes/issues/1667)) ([467d70e](https://github.com/paruff/fawkes/commit/467d70e8c7f585929762c7138d94544fe39a568e))
* **deps:** bump hashicorp/azurerm in /infra/azure ([1df301c](https://github.com/paruff/fawkes/commit/1df301c4dbca1a3a98055c14f4926ac59a0f7cc5))
* **deps:** bump hashicorp/azurerm in /infra/azure ([c4bd897](https://github.com/paruff/fawkes/commit/c4bd8972448ada529f785c3de29d11ce7e1b8347))
* **deps:** bump hashicorp/azurerm in /infra/azure ([4de86ee](https://github.com/paruff/fawkes/commit/4de86ee849d44531cb2184458a002ea7239fb978))
* **deps:** bump hashicorp/http from 3.5.0 to 3.6.0 in /infra/azure ([f731213](https://github.com/paruff/fawkes/commit/f731213de269949af33e8bfc8d7ee3bd5517148a))
* **deps:** bump hashicorp/http from 3.5.0 to 3.6.0 in /infra/azure ([c7c5895](https://github.com/paruff/fawkes/commit/c7c58951f3d55764a80ddba36f059db30239274e))
* **deps:** bump hashicorp/http from 3.6.0 to 3.6.1 in /infra/azure ([#1633](https://github.com/paruff/fawkes/issues/1633)) ([d660405](https://github.com/paruff/fawkes/commit/d660405bfbb15a4ce2d40fc147b52e0a36cc74ca))
* **deps:** bump hashicorp/kubernetes from 3.2.0 to 3.2.1 in /infra/aws ([c5d2504](https://github.com/paruff/fawkes/commit/c5d2504f6795c7548c65a4a6f985e0fb3fd62fec))
* **deps:** bump hashicorp/kubernetes from 3.2.0 to 3.2.1 in /infra/aws ([14b90ce](https://github.com/paruff/fawkes/commit/14b90ce272a6cdf0f52916a7ebbfa0c0f8be0537))
* **deps:** bump hashicorp/time from 0.13.1 to 0.14.0 in /infra/azure ([eb617f1](https://github.com/paruff/fawkes/commit/eb617f10a03469a8636d49ed77fd5e739c703922))
* **deps:** bump hashicorp/time from 0.13.1 to 0.14.0 in /infra/azure ([3df31a6](https://github.com/paruff/fawkes/commit/3df31a69cd770113c5f81f520d1c0ceab109847e))
* **deps:** bump hashicorp/time from 0.14.0 to 0.14.1 in /infra/azure ([#1632](https://github.com/paruff/fawkes/issues/1632)) ([611f09c](https://github.com/paruff/fawkes/commit/611f09c823f6f27d9a4f1f04ec45f8df040473fa))
* **deps:** bump infracost/actions from 3 to 4 ([26be72d](https://github.com/paruff/fawkes/commit/26be72d22330f816baec1bc9a07203334a0da98d))
* **deps:** bump infracost/actions from 3 to 4 ([a13bb4d](https://github.com/paruff/fawkes/commit/a13bb4d9595a2b67ada9ae4d03ab11995eb127f5))
* **deps:** bump py-cov-action/python-coverage-comment-action ([7ba7b31](https://github.com/paruff/fawkes/commit/7ba7b31cb03e362cbc2a71dfa0e0d16954a6d33a))
* **deps:** bump py-cov-action/python-coverage-comment-action from 4.1 to 4.3 ([8d7edf4](https://github.com/paruff/fawkes/commit/8d7edf479a71f01f08379855217dc5939d1e33fe))
* **deps:** bump pymdown-extensions from 11.0.1 to 11.0.2 ([#1670](https://github.com/paruff/fawkes/issues/1670)) ([ec97e58](https://github.com/paruff/fawkes/commit/ec97e58235d8f335c329d661023144fe0c71a6f4))
* **deps:** bump python from 3.13.14-slim to 3.14.7-slim in /services/mcp-k8s-server ([61f2d43](https://github.com/paruff/fawkes/commit/61f2d434a386036cc24976fbe943854b99b6945b))
* **deps:** bump python in /services/mcp-k8s-server ([d64d6ab](https://github.com/paruff/fawkes/commit/d64d6ab9018fc6de092a7bebd3cf156a09bcb002))
* **deps:** bump python in /services/mcp-k8s-server ([3291a77](https://github.com/paruff/fawkes/commit/3291a774e16b7fa74cae94c759c8cb1973600bb5))
* **deps:** bump python-multipart ([ece6797](https://github.com/paruff/fawkes/commit/ece6797c8bf79822170f4be4758b0afac21400f1))
* **deps:** bump python-multipart from 0.0.27 to 0.0.31 in /services/feedback-bot in the pip group across 1 directory ([6f2eda9](https://github.com/paruff/fawkes/commit/6f2eda9b7aa6d6771060f5a311af502b624decee))
* **deps:** bump sigstore/cosign-installer ([2ddba04](https://github.com/paruff/fawkes/commit/2ddba049b26259f0258d53a4e0ca703af23019a1))
* **deps:** bump sigstore/cosign-installer from 4.1.0 to 4.1.2 in the github-actions-patch group ([3ba6ed5](https://github.com/paruff/fawkes/commit/3ba6ed57ebd5265a8dbf927ed8af5d169c22153b))
* **deps:** bump the github-actions-patch group with 3 updates ([#1672](https://github.com/paruff/fawkes/issues/1672)) ([e912e65](https://github.com/paruff/fawkes/commit/e912e65ce5abf51841c41265e2ec9a15646d4a8f))
* **deps:** bump the go_modules group across 1 directory with 2 updates ([b40d8cc](https://github.com/paruff/fawkes/commit/b40d8ccd05f5b13ba02e80f7780b39d99dd351f9))
* **deps:** bump the go_modules group across 1 directory with 3 updates ([979358c](https://github.com/paruff/fawkes/commit/979358cc16d65c5aaeddbf7b7b083681f6cf85f1))
* **deps:** bump the go_modules group across 1 directory with 3 updates ([9f7783e](https://github.com/paruff/fawkes/commit/9f7783ebb8b2d75a891a51b94660bc6cf79bca74))
* **deps:** bump the npm_and_yarn group across 1 directory with 9 updates ([#1752](https://github.com/paruff/fawkes/issues/1752)) ([62bdc26](https://github.com/paruff/fawkes/commit/62bdc267efc805d5a4856b1e3fa28e5010707b38))
* **deps:** bump the pip group across 19 directories with 6 updates ([3f2f2d0](https://github.com/paruff/fawkes/commit/3f2f2d0d2ebe2e046921a7f46e184b0a1d233f57))
* **deps:** bump the pip group across 19 directories with 6 updates ([01e78eb](https://github.com/paruff/fawkes/commit/01e78eb76827e2ba25d88d27818ebf1a3a03286c))
* **deps:** update mkdocs requirement from &gt;=1.5.3 to &gt;=1.6.1 ([f13fcbb](https://github.com/paruff/fawkes/commit/f13fcbbe1609b222e7fa83a1444aae791b6640e8))
* **deps:** update mkdocs requirement from &gt;=1.5.3 to &gt;=1.6.1 ([29657e8](https://github.com/paruff/fawkes/commit/29657e8238ec8ee8f3e8f7525fc0a2b709533359))
* **deps:** update mkdocs-material requirement from &gt;=9.4.0 to &gt;=9.7.6 ([5c4ce7f](https://github.com/paruff/fawkes/commit/5c4ce7fde6cde51be95ac6f94f526c9641609e61))
* **deps:** update mkdocs-material requirement from &gt;=9.4.0 to &gt;=9.7.6 ([f539264](https://github.com/paruff/fawkes/commit/f539264b2dfa560ecdbfa34c5fa9122ce2b8fe81))
* **deps:** update pymdown-extensions requirement ([919c86d](https://github.com/paruff/fawkes/commit/919c86df7d467204f193876a1a96e41b138c65f0))
* **deps:** update pymdown-extensions requirement ([6c32933](https://github.com/paruff/fawkes/commit/6c329337705e732d589f3d193f0219b6a680c510))
* **deps:** update pymdown-extensions requirement from &gt;=10.0 to &gt;=10.21.3 ([193866b](https://github.com/paruff/fawkes/commit/193866b1921692654b2a2c5996aa9b0709facffd))
* **deps:** update pymdown-extensions requirement from &gt;=10.21.3 to &gt;=11.0.1 ([718487b](https://github.com/paruff/fawkes/commit/718487b563cf8c58e9edaaac3bf43d710e82fcba))
* **docker:** pin all base images to exact published tags (deterministic builds, part 3/3) ([c59f39e](https://github.com/paruff/fawkes/commit/c59f39e4cee13e1dd3a7d3dbe7d416269e6dabae))
* **docker:** pin all base images to exact published tags (deterministic builds, part 3/3) ([dd166d7](https://github.com/paruff/fawkes/commit/dd166d7709c52848e441dbf1d292a72cbb2b88d0))
* **dora-metrics:** remove, replaced by DevLake ([#1817](https://github.com/paruff/fawkes/issues/1817)) ([235f0ef](https://github.com/paruff/fawkes/commit/235f0efa4c530717fe3eac6ebb76fd6f6d211829))
* **golden-path:** bump tracer-bullet and smart-alerting versions ([#1798](https://github.com/paruff/fawkes/issues/1798)) ([7c62857](https://github.com/paruff/fawkes/commit/7c62857b66f8d5d78c36ae9b2a4b232a198d2923))
* **golden-path:** retrigger tracer-bullet and smart-alerting CI ([#1775](https://github.com/paruff/fawkes/issues/1775)) ([90e12ca](https://github.com/paruff/fawkes/commit/90e12ca2cd2895886f67a7c10390c5839d5a081d))
* **golden-path:** retrigger tracer-bullet and smart-alerting CI again ([#1785](https://github.com/paruff/fawkes/issues/1785)) ([fcb6d08](https://github.com/paruff/fawkes/commit/fcb6d088b966f4a8ccc708579405e995afb118ca))
* **jenkins:** remove - Tekton is the sole CI engine going forward ([#1819](https://github.com/paruff/fawkes/issues/1819)) ([0d0eb71](https://github.com/paruff/fawkes/commit/0d0eb7174d6e330dcd28b292badc238c91a953ca))
* **main:** release 0.3.1 ([#1675](https://github.com/paruff/fawkes/issues/1675)) ([67f1835](https://github.com/paruff/fawkes/commit/67f1835ff2972a286df3cd8e2d457482f55622e2))
* **main:** release 0.3.10 ([#1705](https://github.com/paruff/fawkes/issues/1705)) ([5c4f84e](https://github.com/paruff/fawkes/commit/5c4f84e8e39e57d0dea827d2b3c630ca02441eb7))
* **main:** release 0.3.11 ([#1709](https://github.com/paruff/fawkes/issues/1709)) ([9d409b5](https://github.com/paruff/fawkes/commit/9d409b5668ecd5fd8a13fc49be391ff462f385c3))
* **main:** release 0.3.12 ([#1711](https://github.com/paruff/fawkes/issues/1711)) ([a705fdc](https://github.com/paruff/fawkes/commit/a705fdc75da19ecdec60d6bf79447a741bdeebc6))
* **main:** release 0.3.13 ([#1713](https://github.com/paruff/fawkes/issues/1713)) ([66e2a12](https://github.com/paruff/fawkes/commit/66e2a122304efa92d2060f91f94d3ae8b3667c86))
* **main:** release 0.3.14 ([#1716](https://github.com/paruff/fawkes/issues/1716)) ([7e90187](https://github.com/paruff/fawkes/commit/7e90187678a285f93319205705d82adcd7e5441e))
* **main:** release 0.3.15 ([#1719](https://github.com/paruff/fawkes/issues/1719)) ([856d20b](https://github.com/paruff/fawkes/commit/856d20bf2ba54687981e84a098afbf3a7bdee1ff))
* **main:** release 0.3.16 ([#1725](https://github.com/paruff/fawkes/issues/1725)) ([b93feaf](https://github.com/paruff/fawkes/commit/b93feaf5d737c5f55cd8e95b142cd1880180c047))
* **main:** release 0.3.17 ([#1729](https://github.com/paruff/fawkes/issues/1729)) ([776f2d0](https://github.com/paruff/fawkes/commit/776f2d0c2e694d33cce57670cd7d6f5f1af640ee))
* **main:** release 0.3.18 ([#1731](https://github.com/paruff/fawkes/issues/1731)) ([294c96d](https://github.com/paruff/fawkes/commit/294c96d8f3ba2896c781432f0f5e8ebccb3090ec))
* **main:** release 0.3.19 ([#1733](https://github.com/paruff/fawkes/issues/1733)) ([a9b0cea](https://github.com/paruff/fawkes/commit/a9b0ceaa0739702920a2db16600a65d56c7d751c))
* **main:** release 0.3.2 ([#1677](https://github.com/paruff/fawkes/issues/1677)) ([bedb0ea](https://github.com/paruff/fawkes/commit/bedb0ea8d2eddf3b1b6ee31a0a27ac097b5f7718))
* **main:** release 0.3.20 ([#1736](https://github.com/paruff/fawkes/issues/1736)) ([4e28937](https://github.com/paruff/fawkes/commit/4e28937abb26fc282fcd8f17914b8c45249587cd))
* **main:** release 0.3.21 ([#1740](https://github.com/paruff/fawkes/issues/1740)) ([834b0e7](https://github.com/paruff/fawkes/commit/834b0e7f63b0bc3fa6e24dc02d85f01b64576fdf))
* **main:** release 0.3.22 ([#1742](https://github.com/paruff/fawkes/issues/1742)) ([d444605](https://github.com/paruff/fawkes/commit/d444605f51eae17574c401285e632bac059d4217))
* **main:** release 0.3.23 ([#1745](https://github.com/paruff/fawkes/issues/1745)) ([eb5a53d](https://github.com/paruff/fawkes/commit/eb5a53deb8b9dcd8757adffd200102839c67bb6e))
* **main:** release 0.3.24 ([#1748](https://github.com/paruff/fawkes/issues/1748)) ([a8e6eba](https://github.com/paruff/fawkes/commit/a8e6eba53d4a7c35f58e08452977dc1f00e4e548))
* **main:** release 0.3.25 ([#1750](https://github.com/paruff/fawkes/issues/1750)) ([c830968](https://github.com/paruff/fawkes/commit/c830968937ac8549e7cb41f3c445b3047fb5113f))
* **main:** release 0.3.26 ([#1754](https://github.com/paruff/fawkes/issues/1754)) ([d637a4f](https://github.com/paruff/fawkes/commit/d637a4f8c3080dd2bf2413b1fff44c7ff245def7))
* **main:** release 0.3.27 ([#1756](https://github.com/paruff/fawkes/issues/1756)) ([62767f1](https://github.com/paruff/fawkes/commit/62767f188a68504e36118c24776b62538227a8b7))
* **main:** release 0.3.28 ([#1758](https://github.com/paruff/fawkes/issues/1758)) ([89a237d](https://github.com/paruff/fawkes/commit/89a237d50f26bb4a5da1309d372614a494440ded))
* **main:** release 0.3.29 ([#1760](https://github.com/paruff/fawkes/issues/1760)) ([5d56944](https://github.com/paruff/fawkes/commit/5d569445451aafab902e8764c877576b87e71422))
* **main:** release 0.3.3 ([#1682](https://github.com/paruff/fawkes/issues/1682)) ([b0611ea](https://github.com/paruff/fawkes/commit/b0611ea1a9fb777415065e639b1e8b73474bbda5))
* **main:** release 0.3.30 ([#1762](https://github.com/paruff/fawkes/issues/1762)) ([52b40d7](https://github.com/paruff/fawkes/commit/52b40d70703a1f5b628029fdf86a5942fa87b364))
* **main:** release 0.3.31 ([#1766](https://github.com/paruff/fawkes/issues/1766)) ([adcd989](https://github.com/paruff/fawkes/commit/adcd989508b3cb0b408ea127db8679f512451554))
* **main:** release 0.3.32 ([#1769](https://github.com/paruff/fawkes/issues/1769)) ([d64f0ba](https://github.com/paruff/fawkes/commit/d64f0ba705c7360c2a8f6fddb4c06ea2c25d38f9))
* **main:** release 0.3.33 ([#1770](https://github.com/paruff/fawkes/issues/1770)) ([5325b9e](https://github.com/paruff/fawkes/commit/5325b9ecf89b1fd7eca6936e49b7e4dada793433))
* **main:** release 0.3.34 ([#1773](https://github.com/paruff/fawkes/issues/1773)) ([eb1ebb5](https://github.com/paruff/fawkes/commit/eb1ebb582bd2cfb210ba3240918aff2a95cb6c4b))
* **main:** release 0.3.35 ([#1776](https://github.com/paruff/fawkes/issues/1776)) ([5618557](https://github.com/paruff/fawkes/commit/56185574ae8797c9bf8a36e136ae46b4c1c5d231))
* **main:** release 0.3.35 ([#1778](https://github.com/paruff/fawkes/issues/1778)) ([5bdf30a](https://github.com/paruff/fawkes/commit/5bdf30af3f4003e7b580259804af08506c394c4c))
* **main:** release 0.3.36 ([#1779](https://github.com/paruff/fawkes/issues/1779)) ([da551d9](https://github.com/paruff/fawkes/commit/da551d9ccd4c0ca78405e85ac8c0ad6287080e9a))
* **main:** release 0.3.37 ([#1782](https://github.com/paruff/fawkes/issues/1782)) ([5cf68f8](https://github.com/paruff/fawkes/commit/5cf68f8a556af3f07676a73c8734e9539296b5a3))
* **main:** release 0.3.38 ([#1784](https://github.com/paruff/fawkes/issues/1784)) ([8541308](https://github.com/paruff/fawkes/commit/8541308d7d8cc555d7283aba00ece766858bce2a))
* **main:** release 0.3.39 ([#1786](https://github.com/paruff/fawkes/issues/1786)) ([33306e1](https://github.com/paruff/fawkes/commit/33306e1c4f5d84a44848e36f9e56ec0e8b7ce554))
* **main:** release 0.3.4 ([#1684](https://github.com/paruff/fawkes/issues/1684)) ([7f60504](https://github.com/paruff/fawkes/commit/7f605049d8c258752c844aa4b57e5a7acdf0c53f))
* **main:** release 0.3.40 ([#1788](https://github.com/paruff/fawkes/issues/1788)) ([83c9043](https://github.com/paruff/fawkes/commit/83c90438c9e081f579fd0c4997e52a066e99e13e))
* **main:** release 0.3.41 ([#1790](https://github.com/paruff/fawkes/issues/1790)) ([2d69b08](https://github.com/paruff/fawkes/commit/2d69b085b978926715b24c8d39afe07cd76c8061))
* **main:** release 0.3.42 ([#1793](https://github.com/paruff/fawkes/issues/1793)) ([1152b47](https://github.com/paruff/fawkes/commit/1152b47342d71b209ce192be038c3fa959e47c48))
* **main:** release 0.3.43 ([#1800](https://github.com/paruff/fawkes/issues/1800)) ([e2f454c](https://github.com/paruff/fawkes/commit/e2f454c485fea9674bd854b5215aab2d1ba65aea))
* **main:** release 0.3.44 ([#1802](https://github.com/paruff/fawkes/issues/1802)) ([fdcbb8d](https://github.com/paruff/fawkes/commit/fdcbb8d3f4862fb2a1132274a422912156124b99))
* **main:** release 0.3.45 ([#1810](https://github.com/paruff/fawkes/issues/1810)) ([bbd2f96](https://github.com/paruff/fawkes/commit/bbd2f967f3721de52b036af96403271aa7c67ca5))
* **main:** release 0.3.46 ([#1812](https://github.com/paruff/fawkes/issues/1812)) ([5238ee9](https://github.com/paruff/fawkes/commit/5238ee972bb1d7136a16c3b10ef66e6d2533eb95))
* **main:** release 0.3.47 ([#1820](https://github.com/paruff/fawkes/issues/1820)) ([c376e57](https://github.com/paruff/fawkes/commit/c376e571e60f32933117a32648d6adbae6f7a4d2))
* **main:** release 0.3.5 ([#1687](https://github.com/paruff/fawkes/issues/1687)) ([0134a3d](https://github.com/paruff/fawkes/commit/0134a3d25f2d3b02fe086f30ce9b407d2dfd847f))
* **main:** release 0.3.6 ([#1689](https://github.com/paruff/fawkes/issues/1689)) ([d966127](https://github.com/paruff/fawkes/commit/d9661277eedab90ae63f6c527b29e75e154ad252))
* **main:** release 0.3.7 ([#1691](https://github.com/paruff/fawkes/issues/1691)) ([2afe9b1](https://github.com/paruff/fawkes/commit/2afe9b11ffcc43af56a135ee74feb4f020bb44ea))
* **main:** release 0.3.8 ([#1698](https://github.com/paruff/fawkes/issues/1698)) ([86e2460](https://github.com/paruff/fawkes/commit/86e2460ab8cb13279b5bf6f6c7ad5782b69c491b))
* **main:** release 0.3.9 ([#1702](https://github.com/paruff/fawkes/issues/1702)) ([091bc83](https://github.com/paruff/fawkes/commit/091bc83fb0b2719e804633786dad3791ec5a00ef))
* **smart-alerting:** update image tag to 57282ad ([#1803](https://github.com/paruff/fawkes/issues/1803)) ([bfc8d4e](https://github.com/paruff/fawkes/commit/bfc8d4e861ebcd43ed693213cea6be66698ef578))
* **tracer-bullet:** bump version to 0.1.1 ([#1768](https://github.com/paruff/fawkes/issues/1768)) ([e180392](https://github.com/paruff/fawkes/commit/e180392062b47f836df386b79ad87d531bd3bce9))
* **tracer-bullet:** remove monorepo copy, superseded by paruff/tracer-bullet ([#1813](https://github.com/paruff/fawkes/issues/1813)) ([0515ed0](https://github.com/paruff/fawkes/commit/0515ed0d1f401515c32dc64180d171a1b0a172ad))
* **workflows:** migrate reusable workflows from uFawkesObs ([c825b3d](https://github.com/paruff/fawkes/commit/c825b3ddbbbb22c853229e79d628e23692e4cdb7))
* **workflows:** migrate reusable workflows from uFawkesObs ([234be0a](https://github.com/paruff/fawkes/commit/234be0aa97cb452c25118d1b5140b271e332c1fb))

## [0.3.47](https://github.com/paruff/fawkes/compare/v0.3.46...v0.3.47) (2026-09-05)


### Chores

* **jenkins:** remove - Tekton is the sole CI engine going forward ([#1819](https://github.com/paruff/fawkes/issues/1819)) ([0d0eb71](https://github.com/paruff/fawkes/commit/0d0eb7174d6e330dcd28b292badc238c91a953ca))

## [0.3.46](https://github.com/paruff/fawkes/compare/v0.3.45...v0.3.46) (2026-09-05)


### Fixed

* **gitops:** exclude devlake from ApplicationSet auto-discovery ([#1814](https://github.com/paruff/fawkes/issues/1814)) ([7e1d8b9](https://github.com/paruff/fawkes/commit/7e1d8b90753e0fceb7b83e23d3ad7d8122d99843))
* **sonarqube:** unblock deploy - dev-mode secrets, required chart fields ([#1816](https://github.com/paruff/fawkes/issues/1816)) ([06fc208](https://github.com/paruff/fawkes/commit/06fc208c83ec04f42fb0695621231d88f7ab59ed))
* **tekton:** exclude from ApplicationSet collision, move core to fawkes namespace ([#1811](https://github.com/paruff/fawkes/issues/1811)) ([0c6abc5](https://github.com/paruff/fawkes/commit/0c6abc5cf4a46cd7553fa58bf69de4ca58a1038b))


### Chores

* **dora-metrics:** remove, replaced by DevLake ([#1817](https://github.com/paruff/fawkes/issues/1817)) ([235f0ef](https://github.com/paruff/fawkes/commit/235f0efa4c530717fe3eac6ebb76fd6f6d211829))
* **tracer-bullet:** remove monorepo copy, superseded by paruff/tracer-bullet ([#1813](https://github.com/paruff/fawkes/issues/1813)) ([0515ed0](https://github.com/paruff/fawkes/commit/0515ed0d1f401515c32dc64180d171a1b0a172ad))

## [0.3.45](https://github.com/paruff/fawkes/compare/v0.3.44...v0.3.45) (2026-09-05)


### Added

* **tekton:** propose deploying Tekton Pipelines + Triggers ([#1659](https://github.com/paruff/fawkes/issues/1659)) ([#1809](https://github.com/paruff/fawkes/issues/1809)) ([a52a7c0](https://github.com/paruff/fawkes/commit/a52a7c023ef443f82f16602621bf4bfee6aa2be7))

## [0.3.44](https://github.com/paruff/fawkes/compare/v0.3.43...v0.3.44) (2026-09-05)


### Fixed

* **ci:** route GitOps updates through PRs; patch smart-alerting CVEs ([#1801](https://github.com/paruff/fawkes/issues/1801)) ([57282ad](https://github.com/paruff/fawkes/commit/57282ade6749622a5bdf9e72c1c3e8ba4324b8ee))

## [0.3.43](https://github.com/paruff/fawkes/compare/v0.3.42...v0.3.43) (2026-09-05)


### Docs

* refresh BACKLOG and DEPLOYMENT_STRATEGY with Phase 3 fixes ([#1799](https://github.com/paruff/fawkes/issues/1799)) ([33ac3ba](https://github.com/paruff/fawkes/commit/33ac3ba3a60aed4204f25cb981fa89a0be55fc25))


### Chores

* **golden-path:** bump tracer-bullet and smart-alerting versions ([#1798](https://github.com/paruff/fawkes/issues/1798)) ([7c62857](https://github.com/paruff/fawkes/commit/7c62857b66f8d5d78c36ae9b2a4b232a198d2923))

## [0.3.42](https://github.com/paruff/fawkes/compare/v0.3.41...v0.3.42) (2026-09-05)


### Added

* **ci:** extend golden path to anomaly-detection; fix GitOps commit race ([#1791](https://github.com/paruff/fawkes/issues/1791)) ([7ae29ed](https://github.com/paruff/fawkes/commit/7ae29edc874de68dc27028f42fa0f43539a2ad14))

## [0.3.41](https://github.com/paruff/fawkes/compare/v0.3.40...v0.3.41) (2026-09-05)


### Fixed

* **security:** resolve the actual Trivy CVE blocking the golden path ([#1789](https://github.com/paruff/fawkes/issues/1789)) ([caf8ba4](https://github.com/paruff/fawkes/commit/caf8ba4588ef859140fbc0b89ab38bdb8ed255bd))

## [0.3.40](https://github.com/paruff/fawkes/compare/v0.3.39...v0.3.40) (2026-09-05)


### Fixed

* **ci:** Trivy SARIF debug output; feat(bdd): smart-alerting.feature steps ([#1787](https://github.com/paruff/fawkes/issues/1787)) ([2b9ede7](https://github.com/paruff/fawkes/commit/2b9ede7b547bb775d6c337f850116c3a963299fc))

## [0.3.39](https://github.com/paruff/fawkes/compare/v0.3.38...v0.3.39) (2026-09-05)


### Chores

* **golden-path:** retrigger tracer-bullet and smart-alerting CI again ([#1785](https://github.com/paruff/fawkes/issues/1785)) ([fcb6d08](https://github.com/paruff/fawkes/commit/fcb6d088b966f4a8ccc708579405e995afb118ca))

## [0.3.38](https://github.com/paruff/fawkes/compare/v0.3.37...v0.3.38) (2026-09-05)


### Fixed

* **ci:** tag pushed images by immutable SHA, not floating :latest ([#1783](https://github.com/paruff/fawkes/issues/1783)) ([babab5e](https://github.com/paruff/fawkes/commit/babab5e7b4a0d0564e741f12baf5501b38a16ba1))
* **golden-path:** fix 4 bugs found live-testing the new plane scripts ([#1781](https://github.com/paruff/fawkes/issues/1781)) ([74095ff](https://github.com/paruff/fawkes/commit/74095ffced8f087d6c8c5b0fb1bad8d64f8f9d85))

## [0.3.37](https://github.com/paruff/fawkes/compare/v0.3.36...v0.3.37) (2026-09-05)


### Docs

* expand golden path planes with security/resources/devex scope ([#1780](https://github.com/paruff/fawkes/issues/1780)) ([55b8c9e](https://github.com/paruff/fawkes/commit/55b8c9e1be668bd55f1c85d537511142d3b948fe))

## [0.3.36](https://github.com/paruff/fawkes/compare/v0.3.35...v0.3.36) (2026-09-05)


### Chores

* **main:** release 0.3.35 ([#1778](https://github.com/paruff/fawkes/issues/1778)) ([5bdf30a](https://github.com/paruff/fawkes/commit/5bdf30af3f4003e7b580259804af08506c394c4c))

## [0.3.35](https://github.com/paruff/fawkes/compare/v0.3.34...v0.3.35) (2026-09-05)


### Added

* **golden-path:** add Security, Resources, and DevEx verification planes ([#1777](https://github.com/paruff/fawkes/issues/1777)) ([7503ecd](https://github.com/paruff/fawkes/commit/7503ecd9f6072e7cfed723c7518448ae7c89d81b))


### Docs

* add golden path verification planes reference ([#1774](https://github.com/paruff/fawkes/issues/1774)) ([1b303a6](https://github.com/paruff/fawkes/commit/1b303a6816d9c3a5b65dbd4b3842f0478c5d1a22))


### Chores

* **golden-path:** retrigger tracer-bullet and smart-alerting CI ([#1775](https://github.com/paruff/fawkes/issues/1775)) ([90e12ca](https://github.com/paruff/fawkes/commit/90e12ca2cd2895886f67a7c10390c5839d5a081d))

## [0.3.34](https://github.com/paruff/fawkes/compare/v0.3.33...v0.3.34) (2026-09-05)


### Fixed

* **ci:** pin Trivy to v0.74.0 in reusable-security-scanning.yml ([#1771](https://github.com/paruff/fawkes/issues/1771)) ([9ceee8b](https://github.com/paruff/fawkes/commit/9ceee8b52f7981f22891d9595c08b8a43254ba32))

## [0.3.33](https://github.com/paruff/fawkes/compare/v0.3.32...v0.3.33) (2026-09-05)


### Chores

* **tracer-bullet:** bump version to 0.1.1 ([#1768](https://github.com/paruff/fawkes/issues/1768)) ([e180392](https://github.com/paruff/fawkes/commit/e180392062b47f836df386b79ad87d531bd3bce9))

## [0.3.32](https://github.com/paruff/fawkes/compare/v0.3.31...v0.3.32) (2026-09-05)


### Fixed

* **gitops:** exclude golden-path apps from ApplicationSet auto-discovery ([#1767](https://github.com/paruff/fawkes/issues/1767)) ([7b35e09](https://github.com/paruff/fawkes/commit/7b35e097e2151464050ddc10431ededfd1781d77))

## [0.3.31](https://github.com/paruff/fawkes/compare/v0.3.30...v0.3.31) (2026-09-05)


### Fixed

* **ci:** install syft before SBOM attestation in reusable-image-signing ([#1765](https://github.com/paruff/fawkes/issues/1765)) ([6f0b09f](https://github.com/paruff/fawkes/commit/6f0b09f894cbc76bf2dc55a55c44c7f7e31340cc))

## [0.3.30](https://github.com/paruff/fawkes/compare/v0.3.29...v0.3.30) (2026-09-05)


### Docs

* correct BACKLOG and DEPLOYMENT_STRATEGY against live state ([#1761](https://github.com/paruff/fawkes/issues/1761)) ([b5e0f2b](https://github.com/paruff/fawkes/commit/b5e0f2bf7a982f5d02e3e4ca618ef68970473397))

## [0.3.29](https://github.com/paruff/fawkes/compare/v0.3.28...v0.3.29) (2026-09-05)


### Fixed

* **infra:** remove hardcoded storageClass: standard, fix ArgoCD namespace watch ([#1759](https://github.com/paruff/fawkes/issues/1759)) ([37b6bce](https://github.com/paruff/fawkes/commit/37b6bce327b085f432d2dff4ffe6d5197011cf08))

## [0.3.28](https://github.com/paruff/fawkes/compare/v0.3.27...v0.3.28) (2026-09-05)


### Fixed

* **security:** resolve 4 of 5 open Dependabot npm alerts in design-system ([#1757](https://github.com/paruff/fawkes/issues/1757)) ([b2dad85](https://github.com/paruff/fawkes/commit/b2dad850e40e5d8c5937d0249570e738c1e01994))

## [0.3.27](https://github.com/paruff/fawkes/compare/v0.3.26...v0.3.27) (2026-09-05)


### Fixed

* **terraform:** activate Azure Blob remote state backend for infra/azure ([#1755](https://github.com/paruff/fawkes/issues/1755)) ([8138d4b](https://github.com/paruff/fawkes/commit/8138d4b8b408bbf6d86fa921206fbceac9446302))

## [0.3.26](https://github.com/paruff/fawkes/compare/v0.3.25...v0.3.26) (2026-09-05)


### Fixed

* **smart-alerting:** add auth (AUD-2) and fix a service-breaking import bug ([#1753](https://github.com/paruff/fawkes/issues/1753)) ([2702b65](https://github.com/paruff/fawkes/commit/2702b659c2212faa8f18d02660857d4b2e96d214))


### Chores

* **deps:** bump the npm_and_yarn group across 1 directory with 9 updates ([#1752](https://github.com/paruff/fawkes/issues/1752)) ([62bdc26](https://github.com/paruff/fawkes/commit/62bdc267efc805d5a4856b1e3fa28e5010707b38))

## [0.3.25](https://github.com/paruff/fawkes/compare/v0.3.24...v0.3.25) (2026-09-05)


### Changed

* **postgresql:** consolidate 11 single-tenant CNPG Clusters into one shared cluster ([#1749](https://github.com/paruff/fawkes/issues/1749)) ([c879cbf](https://github.com/paruff/fawkes/commit/c879cbf24b4b812bf36f9b95fdf1449c2131acea))

## [0.3.24](https://github.com/paruff/fawkes/compare/v0.3.23...v0.3.24) (2026-09-05)


### Fixed

* **pipeline:** bump all CNPG Postgres clusters to 17.11, fix segfaulting 16.4 ([#1746](https://github.com/paruff/fawkes/issues/1746)) ([7edfc07](https://github.com/paruff/fawkes/commit/7edfc07dc4895d80aff4eedb74114745897255b4))

## [0.3.23](https://github.com/paruff/fawkes/compare/v0.3.22...v0.3.23) (2026-09-05)


### Fixed

* **pipeline:** fix Jenkins deploy-blocking bugs, CNPG managed.services API break ([#1744](https://github.com/paruff/fawkes/issues/1744)) ([ce89f16](https://github.com/paruff/fawkes/commit/ce89f1666fc69f0e65a4c366221bb80d580c9f4e))

## [0.3.22](https://github.com/paruff/fawkes/compare/v0.3.21...v0.3.22) (2026-09-04)


### Fixed

* **observability:** bump opensearch/otel-collector/tempo, fix deploy-blocking + test bugs ([#1741](https://github.com/paruff/fawkes/issues/1741)) ([cfb400b](https://github.com/paruff/fawkes/commit/cfb400be8d2c7c5170581b0d054e37406ad4c46b))

## [0.3.21](https://github.com/paruff/fawkes/compare/v0.3.20...v0.3.21) (2026-09-04)


### Fixed

* **terraform:** require explicit kms_key_arn in the unused aws/eks module ([#1739](https://github.com/paruff/fawkes/issues/1739)) ([413fbbc](https://github.com/paruff/fawkes/commit/413fbbc4a3e59019789e3ec6d3812efb2dfac978))

## [0.3.20](https://github.com/paruff/fawkes/compare/v0.3.19...v0.3.20) (2026-09-04)


### Fixed

* **observability:** fix 3 BDD bugs, bump ingress-nginx, verify chart versions ([#1734](https://github.com/paruff/fawkes/issues/1734)) ([64ae710](https://github.com/paruff/fawkes/commit/64ae710ba886f6b6577f9811a2d81bbcd91de2f1))

## [0.3.19](https://github.com/paruff/fawkes/compare/v0.3.18...v0.3.19) (2026-09-04)


### Fixed

* **test:** register missing pytest-bdd markers, fix doubled feature path ([#1732](https://github.com/paruff/fawkes/issues/1732)) ([7bb6bb9](https://github.com/paruff/fawkes/commit/7bb6bb9a0dafee54fe5b0bc130aa6aa40896e417))

## [0.3.18](https://github.com/paruff/fawkes/compare/v0.3.17...v0.3.18) (2026-09-04)


### Fixed

* **terraform:** stop overriding EKS module's safe encryption default ([#1730](https://github.com/paruff/fawkes/issues/1730)) ([20af291](https://github.com/paruff/fawkes/commit/20af291f60143d2971a7e1198d4caf48ed53e7b0))

## [0.3.17](https://github.com/paruff/fawkes/compare/v0.3.16...v0.3.17) (2026-09-04)


### Fixed

* **security:** add missing writable /tmp to readOnlyRootFilesystem containers ([#1728](https://github.com/paruff/fawkes/issues/1728)) ([9565eb0](https://github.com/paruff/fawkes/commit/9565eb0f54622e741f5ff72d778f1fd0fc0a6203))
* **security:** unblock tracer-bullet's CI Trivy gate ([#1727](https://github.com/paruff/fawkes/issues/1727)) ([aedd800](https://github.com/paruff/fawkes/commit/aedd800af66775bf994b518bb25c29095eced5ca))

## [0.3.16](https://github.com/paruff/fawkes/compare/v0.3.15...v0.3.16) (2026-09-04)


### Fixed

* **security:** add signature verification to friction-bot slash commands ([#1720](https://github.com/paruff/fawkes/issues/1720)) ([c233e9f](https://github.com/paruff/fawkes/commit/c233e9f593997d7997a5795ecbb7671249f3d2ce))


### Docs

* correct DEPLOYMENT_STRATEGY.md gaps table against verified reality ([#1724](https://github.com/paruff/fawkes/issues/1724)) ([a92c4d4](https://github.com/paruff/fawkes/commit/a92c4d4e3f9ecfe461eecb7b6f2beb586f694f59))

## [0.3.15](https://github.com/paruff/fawkes/compare/v0.3.14...v0.3.15) (2026-09-04)


### Fixed

* **deps:** bump postcss to 8.5.28 for three CVEs ([#1718](https://github.com/paruff/fawkes/issues/1718)) ([46416a7](https://github.com/paruff/fawkes/commit/46416a70a0eec2dd1f5dbd352ec68bd2a0830742))
* **deps:** upgrade storybook to 8 and vite to patched 6.4.3 ([#1717](https://github.com/paruff/fawkes/issues/1717)) ([fdca077](https://github.com/paruff/fawkes/commit/fdca077310b0744a3ef86737feb63c6419a197b7))

## [0.3.14](https://github.com/paruff/fawkes/compare/v0.3.13...v0.3.14) (2026-09-04)


### Fixed

* **deps:** add safe npm overrides for design-system vulns ([#1714](https://github.com/paruff/fawkes/issues/1714)) ([45aa393](https://github.com/paruff/fawkes/commit/45aa39333b3fd94adc3b75b70e31b7e5b646f4fd))

## [0.3.13](https://github.com/paruff/fawkes/compare/v0.3.12...v0.3.13) (2026-09-04)


### Fixed

* **terraform:** require authorized IP ranges for AKS API server ([#1712](https://github.com/paruff/fawkes/issues/1712)) ([23a7e3e](https://github.com/paruff/fawkes/commit/23a7e3eb5951c8d99381c8e21fa8862150aed330))

## [0.3.12](https://github.com/paruff/fawkes/compare/v0.3.11...v0.3.12) (2026-09-04)


### Fixed

* **security:** read-only rootfs for unleash containers ([#1708](https://github.com/paruff/fawkes/issues/1708)) ([e47dc64](https://github.com/paruff/fawkes/commit/e47dc6456f3ec41ded22b97f82728a10e621fb21))
* **terraform:** default SNS topic encryption to AWS-managed key ([#1710](https://github.com/paruff/fawkes/issues/1710)) ([034a40e](https://github.com/paruff/fawkes/commit/034a40eea084bb6fbe42e966bec40c4fba8675c5))

## [0.3.11](https://github.com/paruff/fawkes/compare/v0.3.10...v0.3.11) (2026-09-04)


### Fixed

* **security:** read-only rootfs for plausible containers ([#1707](https://github.com/paruff/fawkes/issues/1707)) ([b10400f](https://github.com/paruff/fawkes/commit/b10400f0199adc4ae53a140329ab5b6fd9219746))
* **terraform:** sync lock and document EKS node SG egress decision ([#1706](https://github.com/paruff/fawkes/issues/1706)) ([002f91f](https://github.com/paruff/fawkes/commit/002f91fcedab9d2f0e3b301858132569531dd8f2))

## [0.3.10](https://github.com/paruff/fawkes/compare/v0.3.9...v0.3.10) (2026-09-04)


### Fixed

* **security:** read-only rootfs for vsm-service deployment ([#1703](https://github.com/paruff/fawkes/issues/1703)) ([dc23cb1](https://github.com/paruff/fawkes/commit/dc23cb1535c18f33783f7edfe70de9ae98fb03eb))


### Docs

* **backlog:** mark resolved follow-up [#1692](https://github.com/paruff/fawkes/issues/1692) in flagged table ([#1704](https://github.com/paruff/fawkes/issues/1704)) ([227d395](https://github.com/paruff/fawkes/commit/227d3953f366efa12adbc60e83e113a812533daa))

## [0.3.9](https://github.com/paruff/fawkes/compare/v0.3.8...v0.3.9) (2026-09-04)


### Added

* **a11y:** note pending metrics in accessibility dashboard ([#1700](https://github.com/paruff/fawkes/issues/1700)) ([e50505a](https://github.com/paruff/fawkes/commit/e50505abe99e110492a7da6eeedea4265f50975b))


### Fixed

* **extensions:** repair data-quality kustomization and ArgoCD path ([#1699](https://github.com/paruff/fawkes/issues/1699)) ([c1bd146](https://github.com/paruff/fawkes/commit/c1bd1461c2875607334168addd680e459e8f1434))
* **terraform:** reject postgres firewall rules without public access ([#1701](https://github.com/paruff/fawkes/issues/1701)) ([15dbed0](https://github.com/paruff/fawkes/commit/15dbed0412ee7f7c6c9d37fbec153cc1395560b1))

## [0.3.8](https://github.com/paruff/fawkes/compare/v0.3.7...v0.3.8) (2026-09-04)


### Fixed

* **terraform:** default EKS endpoint_public_access to false ([#1697](https://github.com/paruff/fawkes/issues/1697)) ([5356bd0](https://github.com/paruff/fawkes/commit/5356bd0b38caaa8d8ffbc3f76595873a93d8fb5d))


### Docs

* **backlog:** fix orphan anchor and track flagged follow-ups ([#1696](https://github.com/paruff/fawkes/issues/1696)) ([583d63a](https://github.com/paruff/fawkes/commit/583d63a34633d97cb022dd8450aa8f499854a484))

## [0.3.7](https://github.com/paruff/fawkes/compare/v0.3.6...v0.3.7) (2026-09-04)


### Added

* **a11y:** provision accessibility dashboard and document program ([#1690](https://github.com/paruff/fawkes/issues/1690)) ([0d003fb](https://github.com/paruff/fawkes/commit/0d003fb2268cd5e62998169e926d5957b6635293))

## [0.3.6](https://github.com/paruff/fawkes/compare/v0.3.5...v0.3.6) (2026-09-04)


### Fixed

* **security:** stop leaking exception text in HTTP responses ([#1688](https://github.com/paruff/fawkes/issues/1688)) ([016c935](https://github.com/paruff/fawkes/commit/016c93532752dcb4a629f9dff9d125812d15a591))

## [0.3.5](https://github.com/paruff/fawkes/compare/v0.3.4...v0.3.5) (2026-09-04)


### Fixed

* **security:** harden securityContext on extensions workloads ([#1686](https://github.com/paruff/fawkes/issues/1686)) ([941a833](https://github.com/paruff/fawkes/commit/941a83373fda68e041cfb8777f0b40d51c16686d))

## [0.3.4](https://github.com/paruff/fawkes/compare/v0.3.3...v0.3.4) (2026-09-04)


### Fixed

* **security:** run mcp-k8s-server and Dockerfile.secure as non-root ([#1685](https://github.com/paruff/fawkes/issues/1685)) ([feaaa61](https://github.com/paruff/fawkes/commit/feaaa614685fd4def81cfb658dced435406bf1c5))
* **security:** scope Spring Boot actuator exposure ([#1683](https://github.com/paruff/fawkes/issues/1683)) ([7a0b4cf](https://github.com/paruff/fawkes/commit/7a0b4cfa086f2441a183dd3d371f757a3c5ee8f0))

## [0.3.3](https://github.com/paruff/fawkes/compare/v0.3.2...v0.3.3) (2026-09-04)


### Fixed

* **terraform:** default VPC public IPs and DB firewall to private ([#1681](https://github.com/paruff/fawkes/issues/1681)) ([422b14c](https://github.com/paruff/fawkes/commit/422b14c5fbe465777010180827546e38bf9bf163))

## [0.3.2](https://github.com/paruff/fawkes/compare/v0.3.1...v0.3.2) (2026-09-02)


### Fixed

* Dependencies already patched; alerts should close. ([#1676](https://github.com/paruff/fawkes/issues/1676)) ([7850715](https://github.com/paruff/fawkes/commit/78507153d29e3d3713f6f2669eb454d244db793b))

## [0.3.1](https://github.com/paruff/fawkes/compare/v0.3.0...v0.3.1) (2026-09-02)


### Added

* add GitOps lifecycle gates to fawkes ([6232d9b](https://github.com/paruff/fawkes/commit/6232d9ba585e67385b87d8d233687f0dd4124b9a))
* add GitOps lifecycle gates to fawkes ([5d41b8b](https://github.com/paruff/fawkes/commit/5d41b8bc4bf75fb85d4837579639edb871f0934e))
* **agents:** add security-agent (Claude Sonnet 4.6, 1×) ([d73e16e](https://github.com/paruff/fawkes/commit/d73e16eb346737f56db5c86bbceef32661585004))
* **agents:** add security-agent.agent.md (Claude Sonnet 4.6, 1x) ([41fc31e](https://github.com/paruff/fawkes/commit/41fc31ee5fae38aacd78d53b8e716b2046488808))
* **agents:** add workflow-focused agents and skills ([17f0fe3](https://github.com/paruff/fawkes/commit/17f0fe3700b9e39a023fbf05949717e8ad457fde))
* **ci:** add release-please automated release proposals ([#1674](https://github.com/paruff/fawkes/issues/1674)) ([63115f6](https://github.com/paruff/fawkes/commit/63115f6e713df688ca177f659dcd204b8236879e))
* **ci:** route [security]/[feature] tags to nvidia nemotron-3 ([a9fc3b5](https://github.com/paruff/fawkes/commit/a9fc3b53532e93acf96d6ff971ca205b74f0e103))
* **ci:** route [security]/[feature] tags to NVIDIA nemotron-3 ([50e0b78](https://github.com/paruff/fawkes/commit/50e0b78253778c41a34cc69e49c2b385cd50eb30))
* **dcp+security:** Backstage template discovery + advisory security scanning ([f92a299](https://github.com/paruff/fawkes/commit/f92a299e52453bad9bdb16f7cf39c1199f4fde20))
* **dcp:** Phase 3b — DORA metrics exporter, AI amplification rules, SPACE aliases ([278a759](https://github.com/paruff/fawkes/commit/278a759ec27e0bc20d6c7e9d60822c0ad891f004))
* **dcp:** wire all 23 services into Backstage catalog + shared template fragments ([0645634](https://github.com/paruff/fawkes/commit/06456347c847db30f3e3d493ed42c31858f6be1f))
* **dev-exp:** make dev-up — single-command local platform with 5 core components ([0535f3b](https://github.com/paruff/fawkes/commit/0535f3b69cc3da1574e4bf01188eac7f684b2b96))
* **dev-exp:** make dev-up — single-command local platform with 5 core components ([95df5c5](https://github.com/paruff/fawkes/commit/95df5c56acf8e8eaac893a204fe6a1a2d75c96c7))
* **dojo:** implement end-to-end runnable White Belt Module 1 lab ([657abb7](https://github.com/paruff/fawkes/commit/657abb77f19f022bc7893efbdc541eb2f382f42e))
* **dojo:** implement White Belt Module 1 lab with validate script and Makefile target ([118fd84](https://github.com/paruff/fawkes/commit/118fd847156fefd464cbf7eab7377fce0251be55))
* **dora-metrics:** deploy DORA metrics exporter via ArgoCD ([f86aeee](https://github.com/paruff/fawkes/commit/f86aeee0b11c3bfa4f40683b7311861de3c409a5))
* **dora-metrics:** deploy the DORA metrics exporter via ArgoCD ([cc8ac6e](https://github.com/paruff/fawkes/commit/cc8ac6e063b997a37b3d8151a0d9e6c238870804))
* **extensions:** move Data/AI layer from platform/ and services/ to extensions/ ([7dc4696](https://github.com/paruff/fawkes/commit/7dc4696bdcc9148678840a2865f0f725ad17733f))
* **infra:** add IRSA support to eks-namespace module, wire for tracer-bullet ([3723b3d](https://github.com/paruff/fawkes/commit/3723b3d7e30d7847d66a89a30f8effd06370636b))
* **infra:** add Terraform bootstrap for state S3+DynamoDB backend ([55871ac](https://github.com/paruff/fawkes/commit/55871acf14890ec73e4f1e7c235b123711174af3))
* **opencode:** add agent skills and project config for free-tier models ([db65444](https://github.com/paruff/fawkes/commit/db654440c9a87c5149916c8764f6cb20a7a899ec))
* **wave-0:** infra prerequisites — remote state, sealed secrets, BATS, DORA ([1658f65](https://github.com/paruff/fawkes/commit/1658f65e439e446fd0d9ba930d0d271865bb711b))
* **wave-1:** tracer bullet — full end-to-end deployment pipeline ([17d8cbb](https://github.com/paruff/fawkes/commit/17d8cbbe90eacef84bd49f5a74cdfb77fa3adac3))
* **wave-2:** observable golden path — OTEL tracing, structured logs, BDD, E2E ([a0681df](https://github.com/paruff/fawkes/commit/a0681df6c75d6c12743654a7ce63efbd1063356b))


### Fixed

* Added python-patch group to dependabot.yml for weekly patch PRs ([#1654](https://github.com/paruff/fawkes/issues/1654)) ([7ad9168](https://github.com/paruff/fawkes/commit/7ad91688504997455d4af4e1a9f1f675094b2aeb))
* Added securityContext to all 4 Penpot deployments ([#1665](https://github.com/paruff/fawkes/issues/1665)) ([09fc629](https://github.com/paruff/fawkes/commit/09fc629b10274d435fb5012c0fff78dbc36c036a))
* **agents:** correct YAML frontmatter delimiters and indentation in gpt41-default, infra-gitops, test-engineer agent files ([087244b](https://github.com/paruff/fawkes/commit/087244bd21c9d2355869db685a7e7de0eca06464))
* **agents:** repair YAML frontmatter in 3 agent files missing from Copilot sessions dropdown ([0c4414c](https://github.com/paruff/fawkes/commit/0c4414cf036fc6e3a9a78a00b0ecb8e5a0b76d7a))
* apply Prettier formatting to markdown files failing CI ([844065d](https://github.com/paruff/fawkes/commit/844065d48b4ba3c4b57c4a25c987bbfdc6cf2772))
* apply shfmt formatting to dev-up.sh and dev-status.sh ([d916d54](https://github.com/paruff/fawkes/commit/d916d54bd4f1056db64be8d62b41fadf0a58c6b5))
* bulk resolve 275 flake8 issues across entire codebase ([574822d](https://github.com/paruff/fawkes/commit/574822dceb2fe508179a8ed80a84aa3069c92a19))
* **ci:** add -upgrade to terraform init to resolve lock file staleness ([b8e7b04](https://github.com/paruff/fawkes/commit/b8e7b044655d6469b4c041290eda44085cbdcdcf))
* **ci:** add coreutils for BATS timeout command ([458b8fc](https://github.com/paruff/fawkes/commit/458b8fc868ba6e53c938e2cce8ab4c454e05a323))
* **ci:** address review findings — pin action versions, improve change detection ([4e3b14e](https://github.com/paruff/fawkes/commit/4e3b14eca630fd13883953a26461c6f16c45020c))
* **ci:** bump go-version 1.24 -&gt; 1.25 to match terratest go.mod requirement ([ca4e8f6](https://github.com/paruff/fawkes/commit/ca4e8f64a9da32318a1a68da2858b8fbe508ef99))
* **ci:** call main-ci-guard reusable workflow at job level ([272d3c5](https://github.com/paruff/fawkes/commit/272d3c51d9e46f51c7d1e83f0e2493defbdc3bb6))
* **ci:** call main-ci-guard reusable workflow at job level ([e38fddc](https://github.com/paruff/fawkes/commit/e38fddc71758218390a28606afec829f6dda16ac))
* **ci:** clear stale git auth header before normalize-step push ([#1641](https://github.com/paruff/fawkes/issues/1641)) ([2994e64](https://github.com/paruff/fawkes/commit/2994e645f29104aa4827f592aca4c492b84f96ef))
* **ci:** consolidate pre-commit hooks, replace black/flake8 with ruff, unify secret scanning ([824573b](https://github.com/paruff/fawkes/commit/824573b79b17b6c1473b6c7803151802ed297f03))
* **ci:** correct nemotron pricing note, fix terraform-install hang ([7cfe765](https://github.com/paruff/fawkes/commit/7cfe765ba4e3129aedd0ed71c16edf3151b2b5b5))
* **ci:** enforce commit convention via pre-commit commit-msg hook ([06e3ef9](https://github.com/paruff/fawkes/commit/06e3ef9278480360dffaee596911e251a6d05e22))
* **ci:** enforce commit convention via pre-commit commit-msg hook ([aeb58ee](https://github.com/paruff/fawkes/commit/aeb58ee72b1d9561b47480a60363b52960af0edb))
* **ci:** fix model provider id, wire up NVIDIA/Gemini, add skills ([3ae251e](https://github.com/paruff/fawkes/commit/3ae251e619fc490c12ee491a234b510ab8b2137a))
* **ci:** fix NVIDIA nemotron model id, doubled prefix required ([70d14c3](https://github.com/paruff/fawkes/commit/70d14c30f9e78e5508b6c072c1115d61efdd8daf))
* **ci:** fix NVIDIA nemotron model id, doubled prefix required ([fa31b01](https://github.com/paruff/fawkes/commit/fa31b0123fb15ad512217b2eeb34bc303021502f))
* **ci:** format markdown and template files for pre-commit base hooks ([20161aa](https://github.com/paruff/fawkes/commit/20161aa5d75a9973cc45a1775b88818ab944c877))
* **ci:** grant actions:read permission for Main CI Guard reusable workflow ([08c2141](https://github.com/paruff/fawkes/commit/08c2141cdb46697b45321b44a750762f54f5e81b))
* **ci:** grant actions:read permission for Main CI Guard reusable workflow ([041c442](https://github.com/paruff/fawkes/commit/041c442fb39cb894ce3fa7d50f7728fdc6b4f31f))
* **ci:** grant actions:write for opencode CLI caching ([17e4ec5](https://github.com/paruff/fawkes/commit/17e4ec5887c64e2d9c8404b36e48ad5f8b4f3630))
* **ci:** grant actions:write so opencode CLI cache can save ([4f29599](https://github.com/paruff/fawkes/commit/4f2959960704b286e2986e40a047437fa97181bc))
* **ci:** install terraform/tflint, fix ask-permission hang ([ff84ebb](https://github.com/paruff/fawkes/commit/ff84ebbebfbdb89defbad423f8430f95fd7e1c5d))
* **ci:** make pre-commit checks PR-scoped and non-mutating ([a7cfdb4](https://github.com/paruff/fawkes/commit/a7cfdb4b2811c384e749cf7ebc5d316c3467abec))
* **ci:** mechanically normalize non-compliant opencode commits ([4aa1762](https://github.com/paruff/fawkes/commit/4aa17624dd3ce5836119671822241f41c582a6d3))
* **ci:** mechanically normalize non-compliant opencode commits ([0b1d05e](https://github.com/paruff/fawkes/commit/0b1d05ee818be8134c3111549967f6834240e20e))
* **ci:** pass needs context via env, not invalid inputs.x ref ([#1666](https://github.com/paruff/fawkes/issues/1666)) ([472fbf5](https://github.com/paruff/fawkes/commit/472fbf5426e6e83cca06921feeadaebdfea4c8c5))
* **ci:** pin mcp-k8s-server image to python 3.13.14 ([5565eff](https://github.com/paruff/fawkes/commit/5565eff148a6de9380632d888c4883d4263712ad))
* **ci:** raise opencode timeout, update actions, fix git identity ([30ef61e](https://github.com/paruff/fawkes/commit/30ef61e9e24429a3338d46d8ac022cfa5c3fee80))
* **ci:** raise opencode timeout, update pinned actions ([578831e](https://github.com/paruff/fawkes/commit/578831e0ae3cf7a47d26267e6b45ddc6b33e629c))
* **ci:** reduce Terraform cache to global plugin cache only to prevent disk exhaustion ([bab4896](https://github.com/paruff/fawkes/commit/bab4896bcad68c50167294cc736e0bb99faf7815))
* **ci:** remove commit-msg hook, add live model resolver ([#1630](https://github.com/paruff/fawkes/issues/1630)) ([68f8894](https://github.com/paruff/fawkes/commit/68f8894240f93688033f50c555a2294d3ac17f05))
* **ci:** remove duplicate `main-ci-guard` job key in main-ci-guard.yml ([f171bff](https://github.com/paruff/fawkes/commit/f171bffd2f7a2c64be2a1c7a89da2a0ee9e93649))
* **ci:** remove duplicate linters, merge python jobs, align coverage gate ([94ce549](https://github.com/paruff/fawkes/commit/94ce549ba3a076b24bff53b66aa794f916e1913c))
* **ci:** remove duplicate main-ci-guard job key in main-ci-guard.yml ([c78b8da](https://github.com/paruff/fawkes/commit/c78b8dac7ad2878addd0c4796d3897ba22d94593))
* **ci:** remove if:always() from security-scanning job to prevent wasted CI minutes on cancellation ([074718b](https://github.com/paruff/fawkes/commit/074718b5a331e28688ef2a8d48a9d99094ee7cf9))
* **ci:** remove orphaned lines from security-scanning job conversion ([8b1a9eb](https://github.com/paruff/fawkes/commit/8b1a9ebc218beba9ce3bafabe30332767ee44db5))
* **ci:** remove Prettier from pre-commit and CI pipeline ([cfb09c0](https://github.com/paruff/fawkes/commit/cfb09c08156ac2b5d8a3df33f35c25ea1f77e082))
* **ci:** remove Prettier from pre-commit and CI pipeline ([28900e7](https://github.com/paruff/fawkes/commit/28900e7cffca2fe505fcc68cb906fa11eb39361b))
* **ci:** remove trailing blank lines from observability terraform files ([b5596ae](https://github.com/paruff/fawkes/commit/b5596aed39c353a9440d242299dd0e27bdba5e6e))
* **ci:** repair broken opencode.yml workflow ([7a80317](https://github.com/paruff/fawkes/commit/7a803173462537db8b1caf4011988ecbae7e46b6))
* **ci:** repair broken opencode.yml workflow ([b5eaf1c](https://github.com/paruff/fawkes/commit/b5eaf1c9e4edbc19bb1fd86f1bcb3ff0ee23e0d7))
* **ci:** repair pre-existing CI failures on main ([3277f8c](https://github.com/paruff/fawkes/commit/3277f8c405b0b777446242c08caf68a4cb36724d))
* **ci:** repair pre-existing CI failures on main ([a60ac3a](https://github.com/paruff/fawkes/commit/a60ac3a8cf1b61846f4cc07e1a7a13a2164ecb2e))
* **ci:** repair reusable-lint.yml indentation and pin valid Trivy tag ([abbdcb6](https://github.com/paruff/fawkes/commit/abbdcb65e56384d086015ff4d4f31d9cc9c95739))
* **ci:** repair reusable-lint.yml indentation and pin valid Trivy tag ([9ba8076](https://github.com/paruff/fawkes/commit/9ba807675fbbfb157b4f1fabf9400e65f2c0fe4c))
* **ci:** resolve 7 failing checks in code-quality workflow ([cd29221](https://github.com/paruff/fawkes/commit/cd2922129497164ec348a2fa152cb84180a234bd))
* **ci:** resolve a11y workflow failures — Lighthouse URL, needs context, JUnit reporter ([c8d9254](https://github.com/paruff/fawkes/commit/c8d925463a5919081932c6ca2f09281b6761936c))
* **ci:** resolve all 5 failing workflow checks ([0601f9c](https://github.com/paruff/fawkes/commit/0601f9c4d42a1ffb7ec4b73cb37db25b4ddd2faa))
* **ci:** resolve CodeQL XSS, Trivy root-user, and missing tfsec binary ([12af4ed](https://github.com/paruff/fawkes/commit/12af4ed9aa768cbebd406c15b53837b16df95822))
* **ci:** resolve pre-existing CI failures across pre-commit and code-quality workflows ([5f9e05c](https://github.com/paruff/fawkes/commit/5f9e05c13228d2d3fc367895973f867f7928f741)), closes [#1442](https://github.com/paruff/fawkes/issues/1442)
* **ci:** resolve systemic CI failures across dependabot PRs ([f7f5cf9](https://github.com/paruff/fawkes/commit/f7f5cf94cea2e3260fbb9b4b24bdb64a757985cc))
* **ci:** resolve systemic CI failures across dependabot PRs ([#1481](https://github.com/paruff/fawkes/issues/1481)-[#1490](https://github.com/paruff/fawkes/issues/1490)) ([a2339be](https://github.com/paruff/fawkes/commit/a2339befcec156c2cc373c3b2c9260c319854c7b))
* **ci:** restore contents/actions permissions to main-ci-guard job ([7d45d6d](https://github.com/paruff/fawkes/commit/7d45d6dadf80bbd8bca825753350c1c999757f71))
* **ci:** restore contents/actions permissions to main-ci-guard job ([9bd8876](https://github.com/paruff/fawkes/commit/9bd8876d53d71c050676b16da0a6b562a20f0bc8))
* **ci:** restore local reusable-security-scanning.yml ([be97315](https://github.com/paruff/fawkes/commit/be97315ef31c5c32de7dd67c8169b41f5d060a0c))
* **ci:** restore local reusable-security-scanning.yml ([641f164](https://github.com/paruff/fawkes/commit/641f1644bd77a60ce259519eb7f3c3cae0bd578e))
* **ci:** scope pre-commit language and terraform checks ([0ce483b](https://github.com/paruff/fawkes/commit/0ce483b8cc82b81077967bc2eed621d160d07936))
* **ci:** setup-trivy version needs v-prefixed GitHub release tag ([e841ba2](https://github.com/paruff/fawkes/commit/e841ba2608f53f714dd68d38a424963de2b8b66d))
* **ci:** split pre-commit workflow into 4 parallel layer jobs ([0535d47](https://github.com/paruff/fawkes/commit/0535d47b0981b30a9c060e37698e4e3379da8933))
* **ci:** stabilize PR workflows and pin trivy action ([3c208f4](https://github.com/paruff/fawkes/commit/3c208f42be41a8eb522ca4614dda3abee2a9bf8b))
* **ci:** standardize Go toolchain to 1.26 across all workflows ([e7e5117](https://github.com/paruff/fawkes/commit/e7e511790ac3b5417e02d4882ab6b0f41a118282))
* **ci:** stop opencode workflow self-retriggering ([05a682f](https://github.com/paruff/fawkes/commit/05a682f789639a87e6391999af57f9c364bafde1))
* **ci:** stop opencode workflow self-retriggering on its own comments ([251a325](https://github.com/paruff/fawkes/commit/251a32529706f9d011f13cb3cd1d401a88278f6a))
* **ci:** swap paid nemotron-3-ultra for free nvidia qwen3 coder ([e517d54](https://github.com/paruff/fawkes/commit/e517d54da6bd33dfdc3e9046dbd86ffbcdb4e812))
* **ci:** tune pre-commit config, ruff rules, and workflow splitting ([8aa08c4](https://github.com/paruff/fawkes/commit/8aa08c4201846b09c83ab9f9e2f7b88fb2ff4c5f))
* **deps:** Fix minimatch ESM/CJS incompatibility breaking Jest coverage ([efb522a](https://github.com/paruff/fawkes/commit/efb522aa0fcebd1da827f5e7fbc91847b776deae))
* **deps:** pin all Python dependencies to exact versions (==) ([e448dcd](https://github.com/paruff/fawkes/commit/e448dcd654a5b3b5fea82bdf52a22621aaa8aa36))
* **deps:** pin all Python dependencies to exact versions (==) — ADR-034 ([a5c5aa1](https://github.com/paruff/fawkes/commit/a5c5aa1b765ba02e81762a9dd14a40572a291f42))
* **deps:** upgrade google.golang.org/api to v0.285.0 for grpc compat ([c1f4269](https://github.com/paruff/fawkes/commit/c1f426958dc903b94c72a1d3c3589b5fe1e45119))
* **deps:** upgrade google.golang.org/api to v0.285.0 for grpc v1.79.3+ compat ([2eaa4b3](https://github.com/paruff/fawkes/commit/2eaa4b368ab2f40bbc82908d97bac74f29a6940c))
* **design-system:** bump npm overrides to close 13 Dependabot alerts ([9ca0478](https://github.com/paruff/fawkes/commit/9ca047802e20200813e8277272fd209bedef75ee))
* **design-system:** bump npm overrides to close 13 Dependabot alerts ([60e0c2d](https://github.com/paruff/fawkes/commit/60e0c2d1637817b3b47b3063edc4636fe4068715))
* **design-system:** bump npm overrides to close 13 Dependabot alerts ([704c25f](https://github.com/paruff/fawkes/commit/704c25fdc16f81c585cca6ac8b2ac4ab83317863))
* **design-system:** refine npm override bump (smaller diff, minimal floors) ([0e08b74](https://github.com/paruff/fawkes/commit/0e08b74f92ac1f78e2f0c485a11688de44e9894a))
* **design-system:** resolve accessibility CI failures ([b828202](https://github.com/paruff/fawkes/commit/b828202eaf18f20d86df47a9ff9313f3f3c1d623))
* **design-system:** resolve minimatch ESM/CJS incompatibility breaking Jest coverage ([7a4eb1b](https://github.com/paruff/fawkes/commit/7a4eb1b9845be0cf5c34780bec3432c2cd7ae19f))
* **dev-exp:** fix box alignment in dev-status and wait on podinfo deployment ([c7c3560](https://github.com/paruff/fawkes/commit/c7c35602dcd3b90c97898fbbce535e23537d5d8f))
* **dev-status:** improve error message for cluster check ([2b85e91](https://github.com/paruff/fawkes/commit/2b85e916c0ff391982dbf6a5c6dc7aeaf4fba6c7))
* **dev-status:** resolve merge conflict with main — align style with 3e0d6ddb ([f98e37c](https://github.com/paruff/fawkes/commit/f98e37c56a8813e6c43a87dc0153e56a21ba9c54))
* disable noisy terraform_standard_module_structure TFLint rule ([683c77b](https://github.com/paruff/fawkes/commit/683c77bad9af8fb8dfa7b473e5e0f83015a993f3))
* **dora-metrics:** add tests/__init__.py to fix CI test collection ([fc34879](https://github.com/paruff/fawkes/commit/fc34879c01ccad30d185b9dbf217aa218ecc3f35))
* **dora-metrics:** fix Dockerfile layout and asyncio scrape crash ([77a20e7](https://github.com/paruff/fawkes/commit/77a20e7faf43be253d79a66235682dcb65439d51))
* **dora-metrics:** fix Dockerfile layout bug and asyncio scrape crash (found via live cluster test) ([e875568](https://github.com/paruff/fawkes/commit/e8755686a2e4e03c0d1a156115764dab91369b17))
* **dora-metrics:** resolve Trivy scan failures blocking Build & Push on main ([84c784a](https://github.com/paruff/fawkes/commit/84c784a42b8e562cb2abb1b9579e8cd212c59af1))
* **dora-metrics:** resolve Trivy scan failures blocking Build & Push on main ([fa94a80](https://github.com/paruff/fawkes/commit/fa94a80c635c039f88c049c51f845d3098aaab55))
* eliminate JS-context XSS sink in nasa-tlx page ([7782c2f](https://github.com/paruff/fawkes/commit/7782c2f7340dcd4e7a1aab067977cad0054eb820))
* Fixed all Dependabot alerts via dependency bumps + overrides ([#1657](https://github.com/paruff/fawkes/issues/1657)) ([7f6e573](https://github.com/paruff/fawkes/commit/7f6e57332665ba1d8079a6d71e46b07028de4ae3))
* Fixed sealed-secrets ArgoCD app: OCI source, v2.19.3 ([#1653](https://github.com/paruff/fawkes/issues/1653)) ([9d57a13](https://github.com/paruff/fawkes/commit/9d57a138e039767fbe16662821776037591c14a5))
* **gitops:** update pre-commit template for repo compatibility ([24b2740](https://github.com/paruff/fawkes/commit/24b2740b056373c74a7d08523486dbb4c3802374))
* **gitops:** update pre-commit template for repo compatibility ([9d4ce91](https://github.com/paruff/fawkes/commit/9d4ce91ab18ab550563445d4646c050cc2b4abc3))
* **infra:** add node_provisioning_profile to azure/aks module ([4ab7fb5](https://github.com/paruff/fawkes/commit/4ab7fb55fd156c26e6efaa2a3405f0a06a6e413b))
* **infra:** add node_provisioning_profile to azure/kubernetes-cluster module ([ef4f952](https://github.com/paruff/fawkes/commit/ef4f952ee8c5eab332cb4b30ae6c061b1633e900))
* **infra:** add node_provisioning_profile to azure/kubernetes-cluster module ([2ba730e](https://github.com/paruff/fawkes/commit/2ba730ead5087d3ef1f79c3449da755ea660c0e9))
* **infra:** pin azurerm provider below v5 in aks module ([3d58d3d](https://github.com/paruff/fawkes/commit/3d58d3d5f9357feff24c1ffd205a762e75eea6ec))
* **infra:** pin azurerm provider below v5 in aks module ([8feeeca](https://github.com/paruff/fawkes/commit/8feeeca603f2002f28c3b90934de1eefe9a99b7f))
* **infra:** pin azurerm provider version and fix vnet module for v5 ([b01da8e](https://github.com/paruff/fawkes/commit/b01da8e86643163d9fcc38b9ff44cf9876b11949))
* **infra:** remove unrestricted SSH ingress defaults from AWS security groups ([#1650](https://github.com/paruff/fawkes/issues/1650)) ([29774ef](https://github.com/paruff/fawkes/commit/29774efc9ead312a488315c9b3c4a4d4bc06c134)), closes [#1588](https://github.com/paruff/fawkes/issues/1588)
* **infra:** remove unused tags variable from eks-namespace module ([a93e723](https://github.com/paruff/fawkes/commit/a93e72391c744ac2430e2901d9109da45714990f))
* **infra:** remove wildcard source_address_prefix from azure/vnet example ([650085f](https://github.com/paruff/fawkes/commit/650085fb92d4a0ea241fbb22ac635541f0d5cc93))
* **infra:** remove wildcard source_address_prefix from azure/vnet example ([759db03](https://github.com/paruff/fawkes/commit/759db030338c6fb5250258d63502c7ba29dd9525))
* **infra:** restore azure/database and azure/vnet modules ([a4cd986](https://github.com/paruff/fawkes/commit/a4cd986071c0e87de978478ab27c91852777df90))
* **infra:** tighten insecure SG/endpoint defaults in unused AWS modules ([41992d8](https://github.com/paruff/fawkes/commit/41992d8a86ae6533f14b2b44c58188662f372a00))
* **infra:** tighten insecure SG/endpoint defaults in unused AWS modules ([54b1302](https://github.com/paruff/fawkes/commit/54b13023f9895ee9856c53c7050c0b6919ab195b))
* **infra:** update Azure resources for azurerm v5.0 breaking schema changes ([2370616](https://github.com/paruff/fawkes/commit/237061625dfaaafef2a42de84da68e4f0a6e0b80))
* **infra:** update Azure resources for azurerm v5.0 breaking schema changes ([ec91f83](https://github.com/paruff/fawkes/commit/ec91f839f4562ae93f02887e0bfc5e3445270a10))
* **infra:** upgrade AWS provider lock to 6.49.0 — resolves version constraint conflict ([e0dc4b1](https://github.com/paruff/fawkes/commit/e0dc4b183914f3c200431920c080fa2d1596df77))
* **lint:** resolve ruff findings and apply ruff-format across services ([13db8f5](https://github.com/paruff/fawkes/commit/13db8f57a2c6e80feee76fac783f3efd59477fb8))
* resolve flake8 and markdownlint issues across test and docs files ([193f1e4](https://github.com/paruff/fawkes/commit/193f1e41ec3ec5289eb3f12b3a2a58bb86a11740))
* resolve last markdownlint MD028 blockquote issues ([49af076](https://github.com/paruff/fawkes/commit/49af076ee4330b83b22a483cb5dd28c9842c68c7))
* resolve pre-commit hook failures across all layers ([0640bd8](https://github.com/paruff/fawkes/commit/0640bd8ddeee826780a735e0362bade5cb9fcafd))
* resolve remaining flake8/markdownlint issues, disable MD036 ([85e41e6](https://github.com/paruff/fawkes/commit/85e41e67eb991e28b118b51ce89c080c28f5cd21))
* restrict CORS wildcard origins and add root CODEOWNERS ([968b271](https://github.com/paruff/fawkes/commit/968b2711777b0595ca25faae3a8b2ac69ae9b19c))
* restrict CORS wildcard origins and add root CODEOWNERS ([5cd11ac](https://github.com/paruff/fawkes/commit/5cd11ac5c9c4b65297bb4197d4add172b3a10d6e))
* **scripts:** apply shfmt formatting to dev-up.sh and dev-status.sh ([b5724cc](https://github.com/paruff/fawkes/commit/b5724cc4e87b923be47a733a5eca36c02c5b894e))
* **security:** add network_rules default-deny to Azure storage accounts ([8da3fa2](https://github.com/paruff/fawkes/commit/8da3fa265b44eb52fb040d7ee22b11511b0e4391))
* **security:** add network_rules default-deny to Azure storage accounts ([78cfb6b](https://github.com/paruff/fawkes/commit/78cfb6bf82f7a52473965976e2bae66df6f11cc8))
* **security:** escape reflected survey token to close XSS ([#1649](https://github.com/paruff/fawkes/issues/1649)) ([82ae0ba](https://github.com/paruff/fawkes/commit/82ae0ba657f8849d2b58adfd464113a14114927f))
* **security:** harden GKE/AKS/EKS Terraform modules ([#1587](https://github.com/paruff/fawkes/issues/1587)) ([cb6fa69](https://github.com/paruff/fawkes/commit/cb6fa699c9fe5e0e4d9157124f60dfc601109642))
* **security:** narrow RBAC secrets over-grants in Vault and DataHub ClusterRoles ([ae1453e](https://github.com/paruff/fawkes/commit/ae1453ec279a261621839cf28d6bcfdd505894ce))
* **security:** narrow RBAC secrets over-grants in Vault and DataHub ClusterRoles ([4a81f1a](https://github.com/paruff/fawkes/commit/4a81f1a5903f96406dd1ff67b7e21535cf3c6e5d))
* **security:** remove committed Harbor DB password from ConfigMaps ([cfd4562](https://github.com/paruff/fawkes/commit/cfd456271bdd85c310115ab7fc783fed55bd850e))
* **security:** resolve 3 critical CVEs ([26a381c](https://github.com/paruff/fawkes/commit/26a381c3617085ecbbbaceedb54a5436cca033b2))
* **security:** resolve 3 critical CVEs — Trivy, Handlebars, gRPC-Go ([62cf214](https://github.com/paruff/fawkes/commit/62cf2143c70b1f1bca2b1fa4cbcf8caf3c9af14f))
* stop reflecting nasa-tlx query params through server-rendered HTML ([a518b3d](https://github.com/paruff/fawkes/commit/a518b3df5fcd71fd1dbe52003c31dfea405631f0))
* **test:** add securityContext to azure-storage-test fixture pods ([824c92b](https://github.com/paruff/fawkes/commit/824c92b4e5211b5c24f00925e41d126f923a1c1f))
* **test:** add securityContext to azure-storage-test fixture pods ([90fe4e1](https://github.com/paruff/fawkes/commit/90fe4e18b39373682b4938dc764b19a5d3205756))
* **tracer-bullet:** wire IRSA role via envsubst, mount SA token ([#1631](https://github.com/paruff/fawkes/issues/1631)) ([8ca840e](https://github.com/paruff/fawkes/commit/8ca840e02d193ef90ba1eb3eb26cb4cf385203e8))
* update audit summaries, test strategy docs, and formatting ([6b95e81](https://github.com/paruff/fawkes/commit/6b95e81e4c60390d9dd4d1f836ec3f454c39eb1c))
* **wave-0:** address review blockers — cross-platform date, gitignore, labels ([3c00528](https://github.com/paruff/fawkes/commit/3c00528a146a658563b23c9979413d2c2a5628a8))
* **wave-1:** address review — Trivy gate, type hints, logging, shebangs ([21eee39](https://github.com/paruff/fawkes/commit/21eee39965c648ab9615e53f5a3ecbc8301e0f4c))
* **wave-2:** address review — labels, OTLP toggle, PromQL, prereqs ([721410a](https://github.com/paruff/fawkes/commit/721410a35141ba83d2bc47a04a7c90e09018b5e2))
* **workflows:** replace ternary operators in reusable-accessibility.yml ([4a27967](https://github.com/paruff/fawkes/commit/4a27967c4b1713c55edb7c2e6252186f5e8cb467))


### Docs

* add build report for design-system npm override bump ([28725c6](https://github.com/paruff/fawkes/commit/28725c6cc825b2ffe2b6352b769284e53c7e3be3))
* add build report for securityContext hardening ([#1583](https://github.com/paruff/fawkes/issues/1583)) ([01ad26d](https://github.com/paruff/fawkes/commit/01ad26df5b867258750d336dcbebf4540d951805))
* add build report for securityContext hardening ([#1584](https://github.com/paruff/fawkes/issues/1584)) ([bd43800](https://github.com/paruff/fawkes/commit/bd438004fd8e736b59c51f2a2d6f278013edc0ad))
* add CI pipeline docs and reusable workflows ([5caaab6](https://github.com/paruff/fawkes/commit/5caaab6b6b90cdfe3549dd010d09c8bc2e27af4d))
* add DEVELOPMENT_WORKFLOW.md — plan/build/review cycle with gemma4:e4b and GitOps branching ([12fb9a7](https://github.com/paruff/fawkes/commit/12fb9a794425b754620be9bc31367fec06dd888b))
* add uFawkes stack ecosystem section ([517e101](https://github.com/paruff/fawkes/commit/517e101edcf5a5db3e6e4d84ecd7d76f9e7d5178))
* **agents:** make test-first explicit, add tdd-workflow skill ([f2d5cf5](https://github.com/paruff/fawkes/commit/f2d5cf5cb7d8cc75bdbb2a8093ec133408d83462))
* **agents:** make test-first explicit, add tdd-workflow skill ([45f0572](https://github.com/paruff/fawkes/commit/45f0572908f1d5ed55dff59828ada7aedc3a361b))
* **agents:** tighten commit-format rule, add opencode skill ([64caeb2](https://github.com/paruff/fawkes/commit/64caeb2d8236e678b47ac7536dc1eb486e5d3d6a))
* **agents:** tighten commit-format rule, add opencode skill ([dae2279](https://github.com/paruff/fawkes/commit/dae22790b169fe78ade7a8fbe9f05afd10a8de8c))
* align AGENTS.md and research docs with DORA/SPACE source material ([2c42fc1](https://github.com/paruff/fawkes/commit/2c42fc18cc00c20bff81534c4357493f3a5d5f67))
* align AGENTS.md and research docs with DORA/SPACE source material ([50a492b](https://github.com/paruff/fawkes/commit/50a492b3cbd91b33ee23faa98f6fd564fa953ba5))
* align README, CHANGELOG, and release process with actual v0.3.0 release ([5919b5b](https://github.com/paruff/fawkes/commit/5919b5bc2fc9b3c99ce53d361d86c2b36ea8edca))
* apply markdownlint formatting fixes ([269b519](https://github.com/paruff/fawkes/commit/269b5191a3a0cc56844bcf38a87b22dd345336c5))
* archive OBE implementation-notes/plan/validation docs ([f08cb8e](https://github.com/paruff/fawkes/commit/f08cb8e714798498f7144dfb6c2447f8334e3026))
* **backlog:** add Jenkins-to-Tekton migration epic, Phase 1 ([#1662](https://github.com/paruff/fawkes/issues/1662)) ([bdff074](https://github.com/paruff/fawkes/commit/bdff074571db3da2d4913d5d6568e56806c2acd4))
* **backlog:** mark 7 completed Wave 0 issues as done ([#1658](https://github.com/paruff/fawkes/issues/1658)) ([b4b8086](https://github.com/paruff/fawkes/commit/b4b80860c2f440c627b653e0f80a8417c410a0c5))
* consolidate AI-generated implementation summaries into docs/implementation-notes/ ([e775604](https://github.com/paruff/fawkes/commit/e775604bde459dfbe115e9770f0b4e7264da7769))
* consolidate docs/ directory (archive OBE docs, fix broken links, ADR status drift) ([3df2eba](https://github.com/paruff/fawkes/commit/3df2ebab76c9ca6c4c6bc95a2bc2631984408901))
* define two-tier deployment model with three explicit getting-started paths ([2d5c4c9](https://github.com/paruff/fawkes/commit/2d5c4c942de7f9f5ac157e26e5034bec1e3cac7f))
* define two-tier deployment model with three getting-started paths ([668e098](https://github.com/paruff/fawkes/commit/668e098687982f340ce50471712d9ad27a1e3250))
* delete zero-reference duplicate/OBE docs ([c4e39f9](https://github.com/paruff/fawkes/commit/c4e39f92a73903c2eb751b328e10a5eecbf63746))
* document never-swallow-exceptions principle in coding standards ([86d23fb](https://github.com/paruff/fawkes/commit/86d23fb5f08aaf2fffcf5e5ec992e4469c4ca3a7))
* document never-swallow-exceptions principle in coding standards ([04a5e36](https://github.com/paruff/fawkes/commit/04a5e3645e843b4dfae3eed9e6636afb89c5bf3e))
* fix GOVERNANCE.md typo and 3 stale ADR status fields ([56b4bc7](https://github.com/paruff/fawkes/commit/56b4bc79a22766fafa33da39da288e62b1fa1499))
* flag stalled CAB formation and snapshot-only ci-pipeline-status ([55163b1](https://github.com/paruff/fawkes/commit/55163b10dcf750f207f824a4191649281c7d0ff4))
* lean AGENTS.md with behavioral guidelines, expand .claudeignore ([1872d91](https://github.com/paruff/fawkes/commit/1872d91d1018728c738b0b0e0deef35432158b2b))
* lean AGENTS.md with behavioral guidelines, expand .claudeignore ([225ec0e](https://github.com/paruff/fawkes/commit/225ec0ea0bfc298024cda0e58d5505ce1a765cff))
* mark dojo repo spin-out complete in ROADMAP ([0a0bb8c](https://github.com/paruff/fawkes/commit/0a0bb8c68ef9422d830af94d15a9702e3ba9787f))
* mark dojo repo spin-out complete in ROADMAP ([2f5847a](https://github.com/paruff/fawkes/commit/2f5847a39e384c83debcb8426d1522481c623e9c))
* move AI-generated summaries to docs/implementation-notes/ ([4a3cee4](https://github.com/paruff/fawkes/commit/4a3cee4ea9dec9d093b07bf49c0463c87c3e6573))
* move dojo curriculum to uFawkesDojo repo ([a120a17](https://github.com/paruff/fawkes/commit/a120a17a00787ff217c81aa2f3c427ffc44d1bf0))
* move dojo curriculum to uFawkesDojo repo ([596955b](https://github.com/paruff/fawkes/commit/596955bf066334b48492df5d23901cf11bd4d92a))
* point README and catalog-info at uFawkesDojo repo ([26d93c0](https://github.com/paruff/fawkes/commit/26d93c0899bd23e29223bc6058d42d1cd1ac7c99))
* point README and catalog-info at uFawkesDojo repo ([0d56c82](https://github.com/paruff/fawkes/commit/0d56c8252d507c02f7d02fadff04eb45159cbd1d))
* **release:** fix version inconsistency — align README, CHANGELOG, and add release guide ([10c33a2](https://github.com/paruff/fawkes/commit/10c33a2c495d0bd795324ad16bb6b6bc2d5eb237))
* remove 44 dead links to now-archived implementation-notes/plan ([f01502d](https://github.com/paruff/fawkes/commit/f01502d29325efb515e181d55ec819c090922e6d))
* remove fictional testimonials and non-existent community links ([1c92412](https://github.com/paruff/fawkes/commit/1c92412dd5bd6ddde1e43b9d7c1e969219baebb7))
* remove fictional testimonials and non-existent community links from README ([ed8dbd0](https://github.com/paruff/fawkes/commit/ed8dbd0c1fc564bb5b9d324f6ed45f4aecef05f3))
* **research:** add DORA research index with summaries and Fawkes implications ([f40274d](https://github.com/paruff/fawkes/commit/f40274d2f3ed680e3cae0661bed2085bd8509d98))
* **superpowers:** add securityContext hardening design for issue [#1583](https://github.com/paruff/fawkes/issues/1583) ([1843af1](https://github.com/paruff/fawkes/commit/1843af1c2cc325c178804d44ce581d5f6ebdc7d2))
* **superpowers:** add securityContext hardening design for issue [#1584](https://github.com/paruff/fawkes/issues/1584) ([4b109dc](https://github.com/paruff/fawkes/commit/4b109dcc4bde2f7fe4b3d0ac3012bae0e561c3b0))
* update plan with post-MVP roadmap (Phases 3-5) ([1b82749](https://github.com/paruff/fawkes/commit/1b827495ac2f45977b953b9d11555cc8eb5fce12))
* update PROJECT_STATUS.md to reflect June 2026 reality ([9844112](https://github.com/paruff/fawkes/commit/98441123d762aadcbb7edd2d46880826baf99ff0))


### Changed

* **ci:** extract composite action for Python environment setup ([9883ee6](https://github.com/paruff/fawkes/commit/9883ee6f9b9f7eb15ad570009b58ace8c64fdb88))


### Chores

* add .claudeignore and CLAUDE.md to workspace ([3dc07ba](https://github.com/paruff/fawkes/commit/3dc07bacdaa25f96ad47ee54dbf0395a5924340b))
* add platform skills to .agents/skills ([78b5441](https://github.com/paruff/fawkes/commit/78b54416656168782b3ddd0f4f53b0ced74f2e11))
* bump pre-commit hooks to latest, move Python to 3.13 ([790635e](https://github.com/paruff/fawkes/commit/790635e8e8279fc8e838bf906ea0639abfc054fe))
* **ci:** add OpenCode GitHub Actions workflow ([4ecf2f8](https://github.com/paruff/fawkes/commit/4ecf2f8d44ed685e6f88b6aae3cd546cf8b19794))
* **ci:** add OpenCode GitHub Actions workflow ([5125f4a](https://github.com/paruff/fawkes/commit/5125f4a6c5f48282d4a1b3ad912dca24d5ad8448))
* **ci:** bump pinned tool versions to latest stable (2026-08) ([fdb9fec](https://github.com/paruff/fawkes/commit/fdb9fec1d99b7594ee4a7b48536490394144104a))
* **ci:** bump pinned tool versions to latest stable (2026-08) ([accbca9](https://github.com/paruff/fawkes/commit/accbca95dd6a9d5516dc69c1b8f3a0d6f5780c9a))
* **ci:** pin all third-party actions to commit SHA (deterministic builds, part 2/3) ([3a213c4](https://github.com/paruff/fawkes/commit/3a213c479ae055df1639bf7096947e61207d8de8))
* **ci:** pin all third-party actions to commit SHA (deterministic builds, part 2/3) ([fa0e7fd](https://github.com/paruff/fawkes/commit/fa0e7fd7ce2c459cfaee404ca400fc8e6c686ad1))
* **ci:** pin all tool versions to latest stable (deterministic builds, part 1/3) ([f3cf0aa](https://github.com/paruff/fawkes/commit/f3cf0aaa6c8afd2f4679b81a9dc3f3224052f890))
* **ci:** pin all tool versions to latest stable for deterministic builds ([b474142](https://github.com/paruff/fawkes/commit/b474142a95399d4d0581a31d4aa9493ecdd084b7))
* **ci:** trigger PR sync after head.sha desync ([922c11b](https://github.com/paruff/fawkes/commit/922c11b864f5c96cd6547730a7dd7abf01f14ab2))
* delete ~180 files of over-engineering ([53e2d54](https://github.com/paruff/fawkes/commit/53e2d54be5f28c04337dbeff7e280df41698aa9d))
* delete ~180 files of over-engineering across the repo ([85795c0](https://github.com/paruff/fawkes/commit/85795c0e0fb3085a566091d46c366d846b309209))
* delete infra/terraform/aks and its orphaned terratest coverage ([86fe38b](https://github.com/paruff/fawkes/commit/86fe38bcacd6aed40c0c6828bfd91425f00ee69f))
* **deps-dev:** bump bandit from 1.8.3 to 1.9.4 ([5c51b04](https://github.com/paruff/fawkes/commit/5c51b04d884c77e5b305f332801fff06423cb17b))
* **deps-dev:** bump bandit from 1.8.3 to 1.9.4 ([fdf1874](https://github.com/paruff/fawkes/commit/fdf1874582f7eac1bf55f7d6b6ae8c70ba23db22))
* **deps-dev:** bump bandit from 1.8.3 to 1.9.4 ([b02984c](https://github.com/paruff/fawkes/commit/b02984c7fda24074f064d610d8fc9a3720e375a5))
* **deps-dev:** bump bandit from 1.8.3 to 1.9.4 ([ed361c0](https://github.com/paruff/fawkes/commit/ed361c0364c88adebf5f9565e256d0d86384e90e))
* **deps-dev:** bump black from 24.10.0 to 26.3.1 in /services/samples/sample-python-app ([229adf8](https://github.com/paruff/fawkes/commit/229adf894a454a7a0819ee62c374eff9d1df3de7))
* **deps-dev:** bump black from 26.3.1 to 26.5.1 ([b4ac8bc](https://github.com/paruff/fawkes/commit/b4ac8bcd265f730cf9008abe47bfea4dc47ab314))
* **deps-dev:** bump black from 26.3.1 to 26.5.1 ([b7f42a8](https://github.com/paruff/fawkes/commit/b7f42a8823f5ab908debaaaf36391e3b3ac461dc))
* **deps-dev:** bump black in /services/samples/sample-python-app ([8984d7b](https://github.com/paruff/fawkes/commit/8984d7b27933bacc6f1005d4940a1f6e6d5c5993))
* **deps-dev:** bump gitpython from 3.1.46 to 3.1.52 ([c3f2018](https://github.com/paruff/fawkes/commit/c3f20189047dab314f9a9572da85ba32265d8d07))
* **deps-dev:** bump gitpython from 3.1.46 to 3.1.52 ([bfa1b37](https://github.com/paruff/fawkes/commit/bfa1b375337dad25e4db21cca32d5ce6d4ea5372))
* **deps-dev:** bump gitpython from 3.1.54 to 3.1.58 ([d234eb1](https://github.com/paruff/fawkes/commit/d234eb1d44ca79f167b1405fd5c8ccce30d0a472))
* **deps-dev:** bump gitpython from 3.1.58 to 3.1.59 ([#1635](https://github.com/paruff/fawkes/issues/1635)) ([dbc2372](https://github.com/paruff/fawkes/commit/dbc2372fe27bc3dc538f4298874af4747d3b3779))
* **deps-dev:** bump gitpython from 3.1.59 to 3.1.60 ([#1669](https://github.com/paruff/fawkes/issues/1669)) ([ea9fc22](https://github.com/paruff/fawkes/commit/ea9fc2271a18ef3398d52a51c5f3c55b8d9b47c8))
* **deps-dev:** bump gitpython in the pip group across 1 directory ([639f929](https://github.com/paruff/fawkes/commit/639f929c220b173a8208c3997a16d50fa8449030))
* **deps-dev:** bump hypothesis from 6.151.9 to 6.157.0 ([a9d4d59](https://github.com/paruff/fawkes/commit/a9d4d59f922c3d3f340d71e3a7d66325642e0cae))
* **deps-dev:** bump hypothesis from 6.151.9 to 6.157.0 ([d40331e](https://github.com/paruff/fawkes/commit/d40331ef84cdb32e731e7510fa342aded69b9b01))
* **deps-dev:** bump hypothesis from 6.157.0 to 6.161.6 ([c176aba](https://github.com/paruff/fawkes/commit/c176abac697a10aab15ad7db78928cf786bd2d94))
* **deps-dev:** bump hypothesis from 6.161.6 to 6.164.0 ([658ec49](https://github.com/paruff/fawkes/commit/658ec495e1c1bd5682df644009e8f307284f9c75))
* **deps-dev:** bump hypothesis from 6.164.0 to 6.165.2 ([45a8d69](https://github.com/paruff/fawkes/commit/45a8d69ef1b46e0cdfb1d4d30a538bf689a475eb))
* **deps-dev:** bump hypothesis from 6.165.2 to 6.165.7 ([e61b71f](https://github.com/paruff/fawkes/commit/e61b71fe1a39802f0e3b14858990bf3ab258881a))
* **deps-dev:** bump hypothesis from 6.165.2 to 6.165.7 ([8811ab3](https://github.com/paruff/fawkes/commit/8811ab3bda370d20fc9ab883bc02562047fb7fe6))
* **deps-dev:** bump hypothesis from 6.165.7 to 6.165.10 ([#1638](https://github.com/paruff/fawkes/issues/1638)) ([6029d3e](https://github.com/paruff/fawkes/commit/6029d3e9e0d3b1b2509f6e01bd2bec1eae4571b6))
* **deps-dev:** bump ipython from 9.11.0 to 9.15.0 ([f5721fa](https://github.com/paruff/fawkes/commit/f5721fa640d89d9610dd11be095495d2a989248c))
* **deps-dev:** bump ipython from 9.15.0 to 9.16.0 ([d2c1563](https://github.com/paruff/fawkes/commit/d2c15637fcef05b412304b25c336dbaf11d39015))
* **deps-dev:** bump ipython from 9.16.0 to 9.16.1 ([0bf0c4d](https://github.com/paruff/fawkes/commit/0bf0c4d52f1d0b961c5ea8cd4a72bae2e0c75aa8))
* **deps-dev:** bump ipython from 9.16.1 to 9.17.0 ([#1671](https://github.com/paruff/fawkes/issues/1671)) ([0977751](https://github.com/paruff/fawkes/commit/097775115b895e4bd44f08cf03f471405db40748))
* **deps-dev:** bump kubernetes from 35.0.0 to 36.0.3 ([18b000e](https://github.com/paruff/fawkes/commit/18b000ed49ca02dd31b730fd0ff43eebcc2af64a))
* **deps-dev:** bump kubernetes from 35.0.0 to 36.0.3 ([0002fc5](https://github.com/paruff/fawkes/commit/0002fc57a01d59fade36dfd1da7159467db77bcd))
* **deps-dev:** bump markdown-it-py from 4.0.0 to 4.2.0 ([8b9fe8c](https://github.com/paruff/fawkes/commit/8b9fe8c61865cd79bc0376a5e86b002aec099672))
* **deps-dev:** bump mypy from 1.19.1 to 2.1.0 ([9e2385a](https://github.com/paruff/fawkes/commit/9e2385a05db181efe1b3156d5540db89ec9e774c))
* **deps-dev:** bump mypy from 1.19.1 to 2.1.0 ([4ea521a](https://github.com/paruff/fawkes/commit/4ea521ac239a6e8eb9bb3233fd45958486e42146))
* **deps-dev:** bump mypy from 2.1.0 to 2.3.0 ([fb8d6d2](https://github.com/paruff/fawkes/commit/fb8d6d2fb07dea1c46268765efb2327acdf92d6b))
* **deps-dev:** bump mypy from 2.3.0 to 2.3.1 ([#1636](https://github.com/paruff/fawkes/issues/1636)) ([88184d1](https://github.com/paruff/fawkes/commit/88184d1fbaf67a3658f1227e52df4f9724e9b9b2))
* **deps-dev:** bump pre-commit from 4.5.1 to 4.6.0 ([6dc5022](https://github.com/paruff/fawkes/commit/6dc5022bd5778e1591a291410bba9d57b5ab5031))
* **deps-dev:** bump pre-commit from 4.5.1 to 4.6.0 ([d04e171](https://github.com/paruff/fawkes/commit/d04e1712312e6a7fd8e486fbd3e1739c9ba56fa9))
* **deps-dev:** bump pre-commit from 4.6.0 to 4.6.1 ([8946467](https://github.com/paruff/fawkes/commit/89464678e78b7ce972b82622659b3ac7a6f27a08))
* **deps-dev:** bump pre-commit from 4.6.1 to 4.6.2 ([bf7e4e8](https://github.com/paruff/fawkes/commit/bf7e4e80d86ba4186c0f71314198e8d2a484a131))
* **deps-dev:** bump pre-commit from 4.6.1 to 4.6.2 ([a524bbf](https://github.com/paruff/fawkes/commit/a524bbf61aaaee5286a7dc87b18d6f478a3faa0e))
* **deps-dev:** bump pylint from 4.0.5 to 4.0.6 ([ab470d1](https://github.com/paruff/fawkes/commit/ab470d1bdbd7e872f598d2b626cc8c405d880622))
* **deps-dev:** bump pylint from 4.0.5 to 4.0.6 ([1f24df2](https://github.com/paruff/fawkes/commit/1f24df205af14e13d58d2c15a05d3ceb27b68c91))
* **deps-dev:** bump pylint from 4.0.6 to 4.0.7 ([09e3000](https://github.com/paruff/fawkes/commit/09e3000f202f2678176f8dbc0edd21466059b9b6))
* **deps-dev:** bump pylint from 4.0.6 to 4.0.7 ([2efd929](https://github.com/paruff/fawkes/commit/2efd9294c51150823a5bca6b0700edc3d004983e))
* **deps-dev:** bump pytest from 9.0.3 to 9.1.1 ([c58a300](https://github.com/paruff/fawkes/commit/c58a30082b36ca52fe4c5d174119aa67d4878dd7))
* **deps-dev:** bump pytest from 9.0.3 to 9.1.1 ([4b8b9d4](https://github.com/paruff/fawkes/commit/4b8b9d45533dafeae464c91ffff4fa7b1c265b8d))
* **deps-dev:** bump pytest-asyncio from 1.3.0 to 1.4.0 ([3c44cae](https://github.com/paruff/fawkes/commit/3c44caed68c9e858ef4496047142ac39c7c164ea))
* **deps-dev:** bump pytest-asyncio from 1.3.0 to 1.4.0 ([37fe0bf](https://github.com/paruff/fawkes/commit/37fe0bf5d55d54fc4d5f55df33f6731a124461ff))
* **deps-dev:** bump pytest-cov from 7.0.0 to 7.1.0 ([b9b2f6f](https://github.com/paruff/fawkes/commit/b9b2f6f3fad5ca3e22ac58b6daee8ac9523d2ae0))
* **deps-dev:** bump pytest-cov from 7.0.0 to 7.1.0 ([038c593](https://github.com/paruff/fawkes/commit/038c5936dc96b03d7379888c4adc070c26011b6f))
* **deps-dev:** bump requests from 2.33.0 to 2.34.2 ([290be0c](https://github.com/paruff/fawkes/commit/290be0ce99eb94a4cb41768015f5ce81f96cbab8))
* **deps-dev:** bump rich from 14.3.3 to 15.0.0 ([a956517](https://github.com/paruff/fawkes/commit/a9565176db8b62fbc17be5c8b6209200fb982180))
* **deps-dev:** bump ruff from 0.15.17 to 0.15.18 ([917fdde](https://github.com/paruff/fawkes/commit/917fdde44e0d61ff04d43cb1b37eeb360e191ec0))
* **deps-dev:** bump ruff from 0.15.17 to 0.15.18 ([0f4503e](https://github.com/paruff/fawkes/commit/0f4503ec5192b9fa20ea3e4f99b24bfc3a01c7a4))
* **deps-dev:** bump ruff from 0.15.18 to 0.15.22 ([f29e3ea](https://github.com/paruff/fawkes/commit/f29e3ead3d0fdda12a98eaf8cac9eecc024082f3))
* **deps-dev:** bump ruff from 0.15.22 to 0.16.0 ([438494b](https://github.com/paruff/fawkes/commit/438494b5bca88dd26c5cdafbfe89b298473e9dd7))
* **deps-dev:** bump ruff from 0.15.6 to 0.15.17 ([e0fdc8c](https://github.com/paruff/fawkes/commit/e0fdc8c81361957c9d5d62cf5c7ae668b748d993))
* **deps-dev:** bump ruff from 0.15.6 to 0.15.17 ([fe9ea2a](https://github.com/paruff/fawkes/commit/fe9ea2aba4b72256b553b371a4c4ed8709170337))
* **deps-dev:** bump ruff from 0.16.0 to 0.16.1 ([6528106](https://github.com/paruff/fawkes/commit/6528106b45a0e10f3bca0238881aa35fb3b85e4a))
* **deps-dev:** bump ruff from 0.16.1 to 0.16.3 ([de5b947](https://github.com/paruff/fawkes/commit/de5b947862165ce3cca5b47bee6928a193e428c5))
* **deps-dev:** bump ruff from 0.16.1 to 0.16.3 ([b9beeec](https://github.com/paruff/fawkes/commit/b9beeecb08efc9be280120bda9610fcdc0bf06bd))
* **deps-dev:** bump ruff from 0.16.3 to 0.16.4 ([#1637](https://github.com/paruff/fawkes/issues/1637)) ([7b04554](https://github.com/paruff/fawkes/commit/7b04554bfa489515b49bf283a0c9726f6829e560))
* **deps-dev:** bump ruff from 0.16.4 to 0.16.5 ([#1668](https://github.com/paruff/fawkes/issues/1668)) ([4badbf7](https://github.com/paruff/fawkes/commit/4badbf7201f8ff2fb1188b51bb05850b5fd9aa2d))
* **deps-dev:** bump ruff from 0.9.10 to 0.15.6 ([7c12a94](https://github.com/paruff/fawkes/commit/7c12a94116782c659bf79acac062efae39175a21))
* **deps-dev:** bump ruff from 0.9.10 to 0.15.6 ([ebd7890](https://github.com/paruff/fawkes/commit/ebd7890e5e542f5fbc27ec4f6c8ca0f5eabb056c))
* **deps-dev:** bump the pip group across 1 directory with 2 updates ([d7df67e](https://github.com/paruff/fawkes/commit/d7df67ecec7db3fad2b73add78e64de1ab9d0f48))
* **deps-dev:** bump the pip group across 1 directory with 2 updates ([46a1948](https://github.com/paruff/fawkes/commit/46a19480386df87788a0f5ef95cc7f9d3f65eb5a))
* **deps-dev:** bump weaviate-client from 4.20.3 to 4.20.4 ([a172861](https://github.com/paruff/fawkes/commit/a172861d6c19da72a1bd118171f6e87fd8a8ff33))
* **deps-dev:** bump weaviate-client from 4.20.3 to 4.20.4 ([c2cf904](https://github.com/paruff/fawkes/commit/c2cf9046898ae14101aea080c08c5c1763bda7db))
* **deps-dev:** bump weaviate-client from 4.20.4 to 4.22.0 ([ce96476](https://github.com/paruff/fawkes/commit/ce9647680c05d80b8ff8b0721a40b0807d2fd1cd))
* **deps-dev:** bump weaviate-client from 4.22.0 to 4.23.0 ([1848253](https://github.com/paruff/fawkes/commit/1848253a070328a50e5b37b6f8bafe4aaf5cf871))
* **deps-dev:** bump weaviate-client from 4.22.0 to 4.23.0 ([f05d0a8](https://github.com/paruff/fawkes/commit/f05d0a8da89db2252d65329308469aab0d20bd84))
* **deps:** bump actions/cache from 5 to 6 ([35797d3](https://github.com/paruff/fawkes/commit/35797d34d554ceacf0858d6882d6bbc3329aa293))
* **deps:** bump actions/cache from 5 to 6 ([1b28249](https://github.com/paruff/fawkes/commit/1b28249b45cd56aea45f6a310b379cfd9722486c))
* **deps:** bump actions/checkout from 4 to 6 ([7a61667](https://github.com/paruff/fawkes/commit/7a616676da2da08a7d043e1f3330d1badb404874))
* **deps:** bump actions/checkout from 4 to 6 ([3003738](https://github.com/paruff/fawkes/commit/30037380e5780fd2d7e77a4515b1bbe5cd8ac2e6))
* **deps:** bump actions/checkout from 6 to 7 ([4f30c84](https://github.com/paruff/fawkes/commit/4f30c84dfc278ac1acaa6e2553a074f5b845e6db))
* **deps:** bump actions/checkout from 6 to 7 ([4c8e34d](https://github.com/paruff/fawkes/commit/4c8e34db4c34d3c9d00177d46709c003b86fbe3e))
* **deps:** bump actions/dependency-review-action from 4 to 5 ([e9d5207](https://github.com/paruff/fawkes/commit/e9d5207a845f2229ab1d3ff9b63d39f903abc986))
* **deps:** bump actions/dependency-review-action from 4 to 5 ([864f486](https://github.com/paruff/fawkes/commit/864f4864200174cdcfa3e6e85f33830f43d11cbf))
* **deps:** bump actions/github-script from 7 to 8 ([f2e502b](https://github.com/paruff/fawkes/commit/f2e502ba970ab913bc0bd80f03136a20ea111e1c))
* **deps:** bump actions/github-script from 7 to 8 ([d462af1](https://github.com/paruff/fawkes/commit/d462af1dc4b23c052c47f8071d5584f6300d8b60))
* **deps:** bump actions/github-script from 8 to 9 ([bbcc094](https://github.com/paruff/fawkes/commit/bbcc0940727a0699b254b715d551f565f4d3d4b9))
* **deps:** bump actions/github-script from 8 to 9 ([9f242d9](https://github.com/paruff/fawkes/commit/9f242d9e9dcc8eba225ced57fd95ae1a0248697b))
* **deps:** bump actions/github-script from 8 to 9 ([8dd47e1](https://github.com/paruff/fawkes/commit/8dd47e1eafe4be6576db3ad7e1171e82bf17b971))
* **deps:** bump actions/github-script from 8 to 9 ([5144733](https://github.com/paruff/fawkes/commit/51447339cd386557c63e5bed517685ee4a331b8b))
* **deps:** bump actions/setup-go from 5 to 6 ([093fcd4](https://github.com/paruff/fawkes/commit/093fcd4f277ca5bd36df849d8865b68e1b9100a7))
* **deps:** bump actions/setup-go from 5 to 6 ([f075955](https://github.com/paruff/fawkes/commit/f0759556c49fbb5eb8e1c702779f39921948e07a))
* **deps:** bump actions/setup-go from 6 to 7 ([7bfbdda](https://github.com/paruff/fawkes/commit/7bfbddaafb0a804a2c2709908265606cd3a0cdfa))
* **deps:** bump actions/setup-node from 6 to 7 ([f1eaa67](https://github.com/paruff/fawkes/commit/f1eaa67e7010a04921d5d3ffaec82f2d28a8219a))
* **deps:** bump actions/setup-python from 6 to 7 ([96aeb0c](https://github.com/paruff/fawkes/commit/96aeb0c47bd407266b1788f901fa5c0c785790a0))
* **deps:** bump anchore/sbom-action from 0.23.0 to 0.23.1 in the github-actions-patch group ([f7a27fd](https://github.com/paruff/fawkes/commit/f7a27fde44cb745ccd24dde35f1cd0f69e7aeef9))
* **deps:** bump anchore/sbom-action from 0.23.1 to 0.24.0 ([d495385](https://github.com/paruff/fawkes/commit/d495385a8be77a0fbc1239c1e00b41dde478bcf5))
* **deps:** bump anchore/sbom-action from 0.23.1 to 0.24.0 ([9175c1d](https://github.com/paruff/fawkes/commit/9175c1d854073949fbdd57b70f37454ece18cdb1))
* **deps:** bump anchore/sbom-action in the github-actions-patch group ([6b3d3dd](https://github.com/paruff/fawkes/commit/6b3d3ddb3ccd0def102d85fd6c43b8edd50eb3eb))
* **deps:** bump anomalyco/opencode/github ([#1639](https://github.com/paruff/fawkes/issues/1639)) ([5a297ca](https://github.com/paruff/fawkes/commit/5a297ca60a1b4dc3e5cbbceb558336c0c4119be5))
* **deps:** bump aquasecurity/setup-trivy from 0.2.6 to 0.3.1 ([ab1702c](https://github.com/paruff/fawkes/commit/ab1702c4c1417cfc8ea59fbfac57cdf0e43fc677))
* **deps:** bump aquasecurity/setup-trivy from 0.2.6 to 0.3.1 ([6bbf970](https://github.com/paruff/fawkes/commit/6bbf97021893704f0fdfe7147b4490056e502665))
* **deps:** bump aquasecurity/trivy-action from 0.28.0 to 0.36.0 ([d98a1d8](https://github.com/paruff/fawkes/commit/d98a1d853a95459aaeb100edd234fc6657377d64))
* **deps:** bump aquasecurity/trivy-action from 0.28.0 to 0.36.0 ([0e50411](https://github.com/paruff/fawkes/commit/0e504114b19769aa894281aa2b17b5df5d66e17c))
* **deps:** bump azure/login from 2 to 3 ([7b27241](https://github.com/paruff/fawkes/commit/7b272417459c9d1670eb7a381677fbaf9912eff3))
* **deps:** bump azure/login from 2 to 3 ([399aa0a](https://github.com/paruff/fawkes/commit/399aa0a214bf9692563af675397b0e7d4dd00876))
* **deps:** bump azure/setup-helm from 4 to 5 ([5575448](https://github.com/paruff/fawkes/commit/55754485e53ce0fb93632d81a41bb27df27c41df))
* **deps:** bump azure/setup-helm from 4 to 5 ([17d13c2](https://github.com/paruff/fawkes/commit/17d13c25359d6d870e1cedb21b011ea3e829f637))
* **deps:** bump azure/setup-kubectl from 4 to 5 ([920af25](https://github.com/paruff/fawkes/commit/920af257e8a6340c89d5a5b95e679c2e61f26eb7))
* **deps:** bump azure/setup-kubectl from 4 to 5 ([68e70a4](https://github.com/paruff/fawkes/commit/68e70a4d0d47302af86a5bca6d32857fed11ef40))
* **deps:** bump docker/build-push-action from 6 to 7 ([484b3f8](https://github.com/paruff/fawkes/commit/484b3f8b356fb482dbe4008b5f0158b44e3fb4a2))
* **deps:** bump docker/build-push-action from 6 to 7 ([9000c36](https://github.com/paruff/fawkes/commit/9000c36eb7d7f83c16697b5ca15f3c4e0f11f543))
* **deps:** bump docker/login-action from 3 to 4 ([b616b5e](https://github.com/paruff/fawkes/commit/b616b5ec1bbc1ad7495ccbbf8a649a82c87577a9))
* **deps:** bump docker/login-action from 3 to 4 ([49e6eb7](https://github.com/paruff/fawkes/commit/49e6eb7a2c0d20caede98b4019bdebd10690a94d))
* **deps:** bump docker/metadata-action from 5 to 6 ([553f43b](https://github.com/paruff/fawkes/commit/553f43ba72309e4dface12bca85e6b532600b82c))
* **deps:** bump docker/metadata-action from 5 to 6 ([d2bb57f](https://github.com/paruff/fawkes/commit/d2bb57f014e436794dd9c90340c05b78c2a7d4a9))
* **deps:** bump docker/setup-buildx-action from 3 to 4 ([7bc3e31](https://github.com/paruff/fawkes/commit/7bc3e3161ab67bce87185bb4c2185f4ef47fb3c0))
* **deps:** bump docker/setup-buildx-action from 3 to 4 ([5b14771](https://github.com/paruff/fawkes/commit/5b147715dbea9aa0cf111bf102edeae65e1d410b))
* **deps:** bump docker/setup-buildx-action from 4.2.0 to 4.3.0 ([#1640](https://github.com/paruff/fawkes/issues/1640)) ([03fe42c](https://github.com/paruff/fawkes/commit/03fe42c06e5609947ed6c7202cf6e9ddb80f50ca))
* **deps:** bump google.golang.org/grpc ([#1673](https://github.com/paruff/fawkes/issues/1673)) ([34ed8a5](https://github.com/paruff/fawkes/commit/34ed8a549b8db6806727f02f85e4e4b0dbf0697c))
* **deps:** bump hashicorp/aws from 6.35.1 to 6.36.0 in /infra/aws ([6c915c6](https://github.com/paruff/fawkes/commit/6c915c6dccbcd626f62862888df5e26edc29c6e8))
* **deps:** bump hashicorp/aws from 6.35.1 to 6.36.0 in /infra/aws ([930f7e4](https://github.com/paruff/fawkes/commit/930f7e420f42f1bdf60ff5086444dbc4a32c2f5d))
* **deps:** bump hashicorp/aws from 6.49.0 to 6.50.0 in /infra/aws ([a95bd67](https://github.com/paruff/fawkes/commit/a95bd671fcca50fcc71b285a1f7957e1cbd8468d))
* **deps:** bump hashicorp/aws from 6.49.0 to 6.50.0 in /infra/aws ([83cd185](https://github.com/paruff/fawkes/commit/83cd18538b5e6d702b83a2c60d6fb395f1ca9f8d))
* **deps:** bump hashicorp/aws from 6.50.0 to 6.51.0 in /infra/aws ([227fa28](https://github.com/paruff/fawkes/commit/227fa28e5a6475ae1812f1f747a8624f53f6f115))
* **deps:** bump hashicorp/aws from 6.50.0 to 6.51.0 in /infra/aws ([af554eb](https://github.com/paruff/fawkes/commit/af554eb273f37e817e7186113075c7d624504f69))
* **deps:** bump hashicorp/aws from 6.57.1 to 6.58.0 in /infra/aws ([03f8f18](https://github.com/paruff/fawkes/commit/03f8f188431ff20386a40e86e6dd57fb51230b68))
* **deps:** bump hashicorp/azurerm from 4.63.0 to 4.64.0 in /infra/azure ([17c89cb](https://github.com/paruff/fawkes/commit/17c89cb2a37f6a570d098fff728b66549daf4c21))
* **deps:** bump hashicorp/azurerm from 4.64.0 to 4.77.0 in /infra/azure ([32ff99c](https://github.com/paruff/fawkes/commit/32ff99c5b0eb0c0ab6023117e04340541f91d29d))
* **deps:** bump hashicorp/azurerm from 4.77.0 to 4.78.0 in /infra/azure ([011a56f](https://github.com/paruff/fawkes/commit/011a56f50908614eac8aa889040ae8efd0ed8601))
* **deps:** bump hashicorp/azurerm from 4.78.0 to 4.81.0 in /infra/azure ([f3db4ce](https://github.com/paruff/fawkes/commit/f3db4cef6609781ac79788abb97c975d19c2f442))
* **deps:** bump hashicorp/azurerm from 4.81.0 to 5.0.1 in /infra/azure ([c0773a9](https://github.com/paruff/fawkes/commit/c0773a95aa344193c33a1a8022194f066163b0b1))
* **deps:** bump hashicorp/azurerm from 5.0.1 to 5.1.0 in /infra/azure ([5a8c0d3](https://github.com/paruff/fawkes/commit/5a8c0d35cb707ebe220895240a32fb03933b41a9))
* **deps:** bump hashicorp/azurerm from 5.0.1 to 5.1.0 in /infra/azure ([9b4b8be](https://github.com/paruff/fawkes/commit/9b4b8be8d8d1917ef4a015631f08f48d9d60b865))
* **deps:** bump hashicorp/azurerm from 5.1.0 to 5.2.0 in /infra/azure ([#1634](https://github.com/paruff/fawkes/issues/1634)) ([e7fade9](https://github.com/paruff/fawkes/commit/e7fade990d37b002b4718017e1426775fde42f87))
* **deps:** bump hashicorp/azurerm from 5.2.0 to 5.3.0 in /infra/azure ([#1667](https://github.com/paruff/fawkes/issues/1667)) ([467d70e](https://github.com/paruff/fawkes/commit/467d70e8c7f585929762c7138d94544fe39a568e))
* **deps:** bump hashicorp/azurerm in /infra/azure ([1df301c](https://github.com/paruff/fawkes/commit/1df301c4dbca1a3a98055c14f4926ac59a0f7cc5))
* **deps:** bump hashicorp/azurerm in /infra/azure ([c4bd897](https://github.com/paruff/fawkes/commit/c4bd8972448ada529f785c3de29d11ce7e1b8347))
* **deps:** bump hashicorp/azurerm in /infra/azure ([4de86ee](https://github.com/paruff/fawkes/commit/4de86ee849d44531cb2184458a002ea7239fb978))
* **deps:** bump hashicorp/azurerm in /infra/azure ([801bcc9](https://github.com/paruff/fawkes/commit/801bcc9282873e4ed35218cc9df130aa904fb597))
* **deps:** bump hashicorp/http from 3.5.0 to 3.6.0 in /infra/azure ([f731213](https://github.com/paruff/fawkes/commit/f731213de269949af33e8bfc8d7ee3bd5517148a))
* **deps:** bump hashicorp/http from 3.5.0 to 3.6.0 in /infra/azure ([c7c5895](https://github.com/paruff/fawkes/commit/c7c58951f3d55764a80ddba36f059db30239274e))
* **deps:** bump hashicorp/http from 3.6.0 to 3.6.1 in /infra/azure ([#1633](https://github.com/paruff/fawkes/issues/1633)) ([d660405](https://github.com/paruff/fawkes/commit/d660405bfbb15a4ce2d40fc147b52e0a36cc74ca))
* **deps:** bump hashicorp/kubernetes from 3.2.0 to 3.2.1 in /infra/aws ([c5d2504](https://github.com/paruff/fawkes/commit/c5d2504f6795c7548c65a4a6f985e0fb3fd62fec))
* **deps:** bump hashicorp/kubernetes from 3.2.0 to 3.2.1 in /infra/aws ([14b90ce](https://github.com/paruff/fawkes/commit/14b90ce272a6cdf0f52916a7ebbfa0c0f8be0537))
* **deps:** bump hashicorp/time from 0.13.1 to 0.14.0 in /infra/azure ([eb617f1](https://github.com/paruff/fawkes/commit/eb617f10a03469a8636d49ed77fd5e739c703922))
* **deps:** bump hashicorp/time from 0.13.1 to 0.14.0 in /infra/azure ([3df31a6](https://github.com/paruff/fawkes/commit/3df31a69cd770113c5f81f520d1c0ceab109847e))
* **deps:** bump hashicorp/time from 0.14.0 to 0.14.1 in /infra/azure ([#1632](https://github.com/paruff/fawkes/issues/1632)) ([611f09c](https://github.com/paruff/fawkes/commit/611f09c823f6f27d9a4f1f04ec45f8df040473fa))
* **deps:** bump infracost/actions from 3 to 4 ([26be72d](https://github.com/paruff/fawkes/commit/26be72d22330f816baec1bc9a07203334a0da98d))
* **deps:** bump infracost/actions from 3 to 4 ([a13bb4d](https://github.com/paruff/fawkes/commit/a13bb4d9595a2b67ada9ae4d03ab11995eb127f5))
* **deps:** bump py-cov-action/python-coverage-comment-action ([7ba7b31](https://github.com/paruff/fawkes/commit/7ba7b31cb03e362cbc2a71dfa0e0d16954a6d33a))
* **deps:** bump py-cov-action/python-coverage-comment-action from 4.1 to 4.3 ([8d7edf4](https://github.com/paruff/fawkes/commit/8d7edf479a71f01f08379855217dc5939d1e33fe))
* **deps:** bump pymdown-extensions from 11.0.1 to 11.0.2 ([#1670](https://github.com/paruff/fawkes/issues/1670)) ([ec97e58](https://github.com/paruff/fawkes/commit/ec97e58235d8f335c329d661023144fe0c71a6f4))
* **deps:** bump python from 3.13.14-slim to 3.14.7-slim in /services/mcp-k8s-server ([61f2d43](https://github.com/paruff/fawkes/commit/61f2d434a386036cc24976fbe943854b99b6945b))
* **deps:** bump python in /services/mcp-k8s-server ([d64d6ab](https://github.com/paruff/fawkes/commit/d64d6ab9018fc6de092a7bebd3cf156a09bcb002))
* **deps:** bump python in /services/mcp-k8s-server ([3291a77](https://github.com/paruff/fawkes/commit/3291a774e16b7fa74cae94c759c8cb1973600bb5))
* **deps:** bump python-multipart ([ece6797](https://github.com/paruff/fawkes/commit/ece6797c8bf79822170f4be4758b0afac21400f1))
* **deps:** bump python-multipart from 0.0.27 to 0.0.31 in /services/feedback-bot in the pip group across 1 directory ([6f2eda9](https://github.com/paruff/fawkes/commit/6f2eda9b7aa6d6771060f5a311af502b624decee))
* **deps:** bump requests ([35c7dad](https://github.com/paruff/fawkes/commit/35c7dadbdff7c3954934d5af5341d8030d61d31e))
* **deps:** bump requests from 2.31.0 to 2.32.4 in /extensions/ai/services/rag ([3b707b6](https://github.com/paruff/fawkes/commit/3b707b69e9c663c509378a6b022b4536501b9a73))
* **deps:** bump requests from 2.31.0 to 2.32.4 in /extensions/data-platform/services/data-quality ([855dafb](https://github.com/paruff/fawkes/commit/855dafb95e42d4a5160e8035758a6a65233ec4b7))
* **deps:** bump requests in /extensions/ai/services/rag ([0525c04](https://github.com/paruff/fawkes/commit/0525c0457b4616e5061a55f99ce4f6b119b7b704))
* **deps:** bump sigstore/cosign-installer ([2ddba04](https://github.com/paruff/fawkes/commit/2ddba049b26259f0258d53a4e0ca703af23019a1))
* **deps:** bump sigstore/cosign-installer from 4.0.0 to 4.1.0 ([35a35a4](https://github.com/paruff/fawkes/commit/35a35a487eed433c9501a6c5b8a1c4f6472751f0))
* **deps:** bump sigstore/cosign-installer from 4.0.0 to 4.1.0 ([5e97681](https://github.com/paruff/fawkes/commit/5e97681b1c938bae3bd123c553958fe44144a822))
* **deps:** bump sigstore/cosign-installer from 4.1.0 to 4.1.2 in the github-actions-patch group ([3ba6ed5](https://github.com/paruff/fawkes/commit/3ba6ed57ebd5265a8dbf927ed8af5d169c22153b))
* **deps:** bump the github-actions-patch group with 3 updates ([#1672](https://github.com/paruff/fawkes/issues/1672)) ([e912e65](https://github.com/paruff/fawkes/commit/e912e65ce5abf51841c41265e2ec9a15646d4a8f))
* **deps:** bump the go_modules group across 1 directory with 2 updates ([b40d8cc](https://github.com/paruff/fawkes/commit/b40d8ccd05f5b13ba02e80f7780b39d99dd351f9))
* **deps:** bump the go_modules group across 1 directory with 3 updates ([979358c](https://github.com/paruff/fawkes/commit/979358cc16d65c5aaeddbf7b7b083681f6cf85f1))
* **deps:** bump the go_modules group across 1 directory with 3 updates ([9f7783e](https://github.com/paruff/fawkes/commit/9f7783ebb8b2d75a891a51b94660bc6cf79bca74))
* **deps:** bump the pip group across 19 directories with 6 updates ([3f2f2d0](https://github.com/paruff/fawkes/commit/3f2f2d0d2ebe2e046921a7f46e184b0a1d233f57))
* **deps:** bump the pip group across 19 directories with 6 updates ([01e78eb](https://github.com/paruff/fawkes/commit/01e78eb76827e2ba25d88d27818ebf1a3a03286c))
* **deps:** update mkdocs requirement from &gt;=1.5.3 to &gt;=1.6.1 ([f13fcbb](https://github.com/paruff/fawkes/commit/f13fcbbe1609b222e7fa83a1444aae791b6640e8))
* **deps:** update mkdocs requirement from &gt;=1.5.3 to &gt;=1.6.1 ([29657e8](https://github.com/paruff/fawkes/commit/29657e8238ec8ee8f3e8f7525fc0a2b709533359))
* **deps:** update mkdocs-material requirement from &gt;=9.4.0 to &gt;=9.7.6 ([5c4ce7f](https://github.com/paruff/fawkes/commit/5c4ce7fde6cde51be95ac6f94f526c9641609e61))
* **deps:** update mkdocs-material requirement from &gt;=9.4.0 to &gt;=9.7.6 ([f539264](https://github.com/paruff/fawkes/commit/f539264b2dfa560ecdbfa34c5fa9122ce2b8fe81))
* **deps:** update pymdown-extensions requirement ([919c86d](https://github.com/paruff/fawkes/commit/919c86df7d467204f193876a1a96e41b138c65f0))
* **deps:** update pymdown-extensions requirement ([6c32933](https://github.com/paruff/fawkes/commit/6c329337705e732d589f3d193f0219b6a680c510))
* **deps:** update pymdown-extensions requirement from &gt;=10.0 to &gt;=10.21.3 ([193866b](https://github.com/paruff/fawkes/commit/193866b1921692654b2a2c5996aa9b0709facffd))
* **deps:** update pymdown-extensions requirement from &gt;=10.21.3 to &gt;=11.0.1 ([718487b](https://github.com/paruff/fawkes/commit/718487b563cf8c58e9edaaac3bf43d710e82fcba))
* **docker:** pin all base images to exact published tags (deterministic builds, part 3/3) ([c59f39e](https://github.com/paruff/fawkes/commit/c59f39e4cee13e1dd3a7d3dbe7d416269e6dabae))
* **docker:** pin all base images to exact published tags (deterministic builds, part 3/3) ([dd166d7](https://github.com/paruff/fawkes/commit/dd166d7709c52848e441dbf1d292a72cbb2b88d0))
* **gitops:** add reusable GitOps templates for product suite ([d0bf37b](https://github.com/paruff/fawkes/commit/d0bf37bd71f40af00a35250495c2bd2ba7c0c13e))
* **workflows:** migrate reusable workflows from uFawkesObs ([c825b3d](https://github.com/paruff/fawkes/commit/c825b3ddbbbb22c853229e79d628e23692e4cdb7))
* **workflows:** migrate reusable workflows from uFawkesObs ([234be0a](https://github.com/paruff/fawkes/commit/234be0aa97cb452c25118d1b5140b271e332c1fb))

## [Unreleased]

### Added

- Focalboard project management integration
- Mattermost collaboration platform integration
- White Belt dojo curriculum (initial modules)
- Chaos engineering integration (planned)

### Changed

- Ongoing documentation improvements and reorganization

## [0.3.0] - 2025-12-25

**Product discovery, design and adoption support**
[GitHub Release](https://github.com/paruff/fawkes/releases/tag/v0.3.0)

### Added

- User research repository structure with Git LFS and file validation
- Research-validated user personas with Backstage catalog integration
- Structured interview guides for platform user research
- Insights Database and Tracking System — REST API with tagging and full-text search
- Research Insights Dashboard with Prometheus metrics exporter
- AT-E3-001 acceptance test validation script for research infrastructure
- Anomaly detection service for platform observability
- AI code review service with multi-provider LLM support
- MCP Kubernetes server for AI-assisted cluster management
- Ansible-based VM provisioning and bootstrapping
- Design system foundations (CSS/JS component library)
- Sample applications and golden-path templates

### Changed

- Documentation restructured into Diataxis-aligned knowledge base
- README navigation and getting-started flow improved
- Root-level markdown files reorganized

## [0.2.0] - 2025-12-23

**AI features and data platform**
[GitHub Release](https://github.com/paruff/fawkes/releases/tag/v0.2.0)

### Added

- Weaviate vector database deployment for RAG (Retrieval-Augmented Generation)
- RAG service for AI context retrieval with Weaviate integration
- RAG indexers for GitHub repositories and Backstage TechDocs
- AI coding assistant configured with telemetry and RAG integration
- AI usage policy documentation and governance framework
- DataHub data catalog with PostgreSQL and OpenSearch backends
- DataHub metadata ingestion for PostgreSQL, Kubernetes, Git, and CI/CD sources
- AT-E2-001 and AT-E2-002 acceptance test runners with report generation
- Security plane — SBOM generation, image signing, and OPA policy enforcement
- DORA metrics automation with Prometheus dashboards

### Changed

- CI/CD pipelines updated to enforce code quality gates (ruff, mypy, shellcheck)
- Observability stack extended with OpenTelemetry tracing

## [0.1.0] - 2025-12-21

**Initial platform foundation**
[GitHub Release](https://github.com/paruff/fawkes/releases/tag/v0.1.0)

### Added

- Core platform architecture and governance documentation
- Jenkins CI/CD with Kubernetes pod/agent support (Configuration as Code)
- Pre-commit hooks for GitOps, Terraform, Kubernetes, and IDP validation
- Infrastructure as Code with Terraform (AWS, Azure modules)
- Kubernetes orchestration manifests and Helm chart foundations
- ArgoCD GitOps application definitions
- Backstage developer portal initial deployment
- Dojo learning system design and belt-progression framework
- Multi-cloud support groundwork (AWS, Azure, GCP)
- Observability stack (Prometheus, Grafana, OpenTelemetry) — initial setup
- CHANGELOG, CONTRIBUTING, and CODE_OF_CONDUCT documentation

[Unreleased]: https://github.com/paruff/fawkes/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/paruff/fawkes/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/paruff/fawkes/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/paruff/fawkes/releases/tag/v0.1.0
