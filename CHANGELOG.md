## 0.6.14 (2026-12-14)
## 0.6.13 (2026-12-04)

### Bug Fixes
* Fixed a `TypeError` that could happen when submitting jobs with job attachments, downloading job output or input, or running `deadline manifest` commands, if the service returned new fields in a queue's job attachment settings. This package now requires `deadline` 0.61.0 or later (below 0.62). (#428)
## 0.6.12 (2026-12-01)

### Bug Fixes
* Fixed installer builds failing while bundling dependencies that no longer support Python 3.9. (#425)
* Fixed an issue where artists with access only to a queue or fleet saw an empty farm list in the submitter. Farms reachable through queue or fleet membership now show up. (#423)

### Compatibility
* Removed support for end-of-life Python 3.9. The package now requires Python 3.10 or newer. Supported Blender versions are unchanged: Blender 3.6 and later already bundle Python 3.10 or newer. Upgrade any standalone Python 3.9 environment used to run the adaptor or submitter before installing this release. (#425)

## 0.6.10 (2026-11-20)

### Features
* You can now set a task run timeout from the Blender submitter. A new **Task Run** row in the Timeouts box on the Job-specific settings tab is off by default and pre-fills 2 days when you turn it on. The setting is saved per scene, and it keeps a hung Blender process (for example, after a GPU error) from holding a worker until someone cancels the task. (#421)

### Bug Fixes
* Tasks now fail when Cycles reports an out-of-memory error. Previously the task kept running and held its worker. (`9670cbb`)
## 0.6.9 (2026-09-22)

### Bug Fixes
* Fixed AWS Console sign-in failing to authenticate from the Blender submitter. The minimum `deadline` dependency is now 0.60.4 with the `console` extra, ensuring `awscrt` is properly included and console-based authentication works correctly. (#392)
## 0.6.8 (2026-09-11)

### Features
* Added support for Blender 5.2. (#388)

### Bug Fixes
* Client script failures (e.g., exceptions during render actions) are now properly surfaced with meaningful error messages instead of silently exiting with code 0. Additionally, renders that completed successfully before a failure are no longer incorrectly marked as failed. (#387)
* Fixed named pipe existence checks failing on Windows with Python 3.13, where an internal CPython change caused `os.path.exists()` to always return `False` for Windows named pipes. (`2834a44`)

## 0.6.7 (2026-07-27)

### Features
* The Blender submitter now uses a unified BaseSubmitter architecture, providing a more consistent and reliable job submission experience. (#366)
## 0.6.6 (2026-07-20)

### Features
* The Blender render submitter now runs pre-GUI hooks before opening the submission dialog, allowing studios to pre-populate dialog fields. Hooks are sourced from the DEADLINE_HOOKS_DIR environment variable, and the confirmation prompt is skipped when `auto_accept` is enabled in settings. (#370)
## 0.6.5 (2026-06-22)

### Features
* The submitter now enables the deadline-cloud-v2 conda channel, allowing jobs to use packages from this channel when rendering on Deadline Cloud. `7ccbc75`
## 0.6.4 (2026-06-03)

### Features
* Added support for Blender 5.1. `9a54a02`
## 0.6.3 (2026-04-23)

### Features
* You will now be notified within Blender if a newer version of the submitter is available. (#329)

### Bug Fixes
* UDIM tiled image files are now correctly resolved and included in job attachments. Previously, textures using UDIM tiling may not have been uploaded with the job. (#339)
## 0.6.2 (2026-04-01)


### Features
* bundle GUI dependencies in the installer (#331) ([`89716ae`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/89716aea8855721e96f4bfb4feb7f99aa2a45189))



## 0.6.1 (2026-02-20)


### Features
* Add support for Blender 5.0 ([`da1e5c9`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/da1e5c9e2d9469a9d1aa52f3111819db7e7b1b31))



## 0.6.0 (2026-01-20)

### BREAKING CHANGES

* Selecting a specific camera in the submitter now overrides markers when rendering (#308) ([`369e368`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/369e36870e4793181dc7c342bf7783e061b7eaa5))


### Features
* Added option to render with the scene's default camera (#308) ([`369e368`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/369e36870e4793181dc7c342bf7783e061b7eaa5))
* Added Blender submitter version info to the about dialog (#316) ([`3d6cbbd`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/3d6cbbdeec5379be62c459d6530ca135dbedb86b))

### Bug Fixes
* gpu_device isn't marked as required in init-data (#274) ([`778cc11`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/778cc11d8a75409e2c31b7efbe21ff9a2388b54b))


## 0.5.5 (2025-08-06)


### Features
* add Blender 4.5 support to installer and repository (#255) ([`c62a4e3`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/c62a4e34316cb0c44d1048fd79a0871306f2deeb))
* Installer now enables the Deadline addon in Blender. (#240) ([`4422a7a`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/4422a7a17952164d5ab98ead5ddcbbbe6e508f38))

### Bug Fixes
* unnecessary brush assets included as job attachments (#257) ([`a99c925`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/a99c925191b8fcb077625dca4f2ea4dbbcbce1b3))

## 0.5.4 (2025-07-02)



### Bug Fixes
* Installer leaves behind empty tmp directory (#235) ([`63a13d7`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/63a13d79281b658d691ca9a29eabbad2de3774f3))
* Asset References on Network Drives are UNC Paths (#231) ([`8162022`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/81620228b00c949f0b29e348423d59e381059553))

## 0.5.3 (2025-04-09)


### Bug Fixes
* "All Renderable Layers" option was rendering every layer in each step when it should only be rendering one layer per step ([`c235b8e`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/c235b8eb646f63503f27930b23be6dbb6bfb90eb))

### Experimental

These changes are experimental and are subject to change without warning
* Experimental support for installing and updating via Blender extensions (#197) ([`9f6b36f`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/9f6b36fc16d117c88ad005f4f3c3bc6e919daa5c))


## 0.5.2 (2025-02-13)


### Features
* output directory and output file prefix are remembered when submitting the same scene (#188) ([`1db21c6`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/1db21c6617dc3b44f6149df707642b42956fb061))


## 0.5.1 (2025-01-14)

### Bug Fixes
* Fixes published release artifacts


## 0.5.0 (2025-01-13)

### BREAKING CHANGES
* The blender-openjd adaptor now requires that gpu_device is specified in init_data. This value can be set to NONE if a GPU is not used.


### Features
* Enable GPU rendering from submitter ([`7a4f8bc`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/7a4f8bc28f55059b77a6f6d31baa39766fe56c98))

### Bug Fixes
* Add OCIO configuration support in SMF ([`3da609b`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/3da609b425cb9eab827b87fc0ff5b1179d6e7854))

## 0.4.5 (2024-12-04)


### Features
* **adaptor**: Add BLENDER_EXECUTABLE environment variable (#156) ([`234c086`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/234c086d3b2626902aba76268f15f3c5e906953d))

### Bug Fixes
* Apply output file prefixes to submitter GUI ([`876348a`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/876348ac5eb8aec11b784dfe83e7ca46570c4793))

## 0.4.4 (2024-11-21)



### Bug Fixes
* Handle '//' in output directories ([`985d5a3`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/985d5a34568706d952d91d43b5910bf9135072e6))
* Use user-specified output directories when applicable ([`e6e97ae`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/e6e97ae058e014d98d9212f1280a53edbe4db646))
* **adaptor**: eevee render engine rename to BLENDER_EEVEE_NEXT for 4.2 (#139) ([`e848012`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/e8480129244c3dc597d20ce06685eab38fc66a84))

## 0.4.3 (2024-10-11)



### Bug Fixes
* Classify auto-detected assets correctly ([`31f9229`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/31f92296ff795c41daee37648add5ab97ea3860d))
* Enable close button  on the submitter dialog in Blender 4.2 (#127) ([`c9582ea`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/c9582eaa46fa09b9829b3bae2ec390436bf022b7))
* Use python-use-system-env to have Blender check PYTHONPATH. (#125) ([`c73bbe2`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/c73bbe2058fb2e61e80d8577164bc229790a6e0d))

## 0.4.2 (2024-09-03)



### Bug Fixes
* correct adaptor override developer option (#117) ([`b8be198`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/b8be1989dfd745cfc04adde35a70b836da0591b5))

## 0.4.1 (2024-05-01)

### Dependencies
* Update deadline requirement from ==0.47.* to ==0.48.* (#100) ([`d41cb26`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/d41cb26a5f0495ae2666cb50701494f6da9c8430))


## 0.4.0 (2024-04-17)

### BREAKING CHANGES
* exclude view layers if not used for rendering (#92) ([`fe29282`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/fe29282bb5fe041ff0a9508054ebfaa0410b0aad))
* set frame override and remove job_settings.py (#91) ([`7a350bb`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/7a350bbb60c8340a235ba5fbbd1268df800428c1))


### Bug Fixes
* override frame range checkbox (#90) ([`a900d7c`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/a900d7cff01ef51510f16f427416026a8b431ec8))

## 0.3.0 (2024-04-01)

### BREAKING CHANGES
* public release (#80) ([`e5af3b7`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/e5af3b71f90b80f2b932220ffe6a1ce044542528))


### Bug Fixes
* Prevents the submission dialog from locking Blender on Linux (#81) ([`7730b11`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/7730b11cf32e0de9756e5c16ee4c349a96e62774))
* include the adaptor deps in the package (#79) ([`fe6f0af`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/fe6f0af9726d10e1bac4c9ad3d3f8500be249e61))
* incorrect package name in create adaptor script (#78) ([`7b92e91`](https://github.com/aws-deadline/deadline-cloud-for-blender/commit/7b92e91fa1edc6c2974f80971afe93194d745797))

## 0.2.2 (2024-03-26)


### Features
* swap to qtpy (#75) ([`b5c0c3a`](https://github.com/casillas2/deadline-cloud-for-blender/commit/b5c0c3ad09729b63a0431f07a9c2ffa68b7f27f3))
* Adds telemetry events to submitter and adaptor (#63) ([`8f0fb2d`](https://github.com/casillas2/deadline-cloud-for-blender/commit/8f0fb2d85f2c9054eaceb384df1cd4711ec76ed6))

### Bug Fixes
* include the adaptor deps in the package (#74) ([`ae09907`](https://github.com/casillas2/deadline-cloud-for-blender/commit/ae0990753d0f31dbf8cfd4805191b44661458c9e))
* include deadline-cloud in the adaptor packaging script (#73) ([`9de3146`](https://github.com/casillas2/deadline-cloud-for-blender/commit/9de31469a1485901d40a0993cbee36838c8774fa))

## 0.2.1 (2024-03-15)

### Chores
* update deps deadline-cloud 0.40 (#60) ([`cebd1c4`](https://github.com/casillas2/deadline-cloud-for-blender/commit/ced54bfef7bfbcc9743e0f2660942528b326fb6a))

## 0.2.0 (2024-03-08)

### BREAKING CHANGES
* updated openjd-runtime to 0.5.* (#54) ([`3fcc0e8`](https://github.com/casillas2/deadline-cloud-for-blender/commit/3fcc0e8dff8790cb856b8e3e1c86cdeffc6bffea))


### Bug Fixes
* remove variables from bl_info (#53) ([`4d0cda6`](https://github.com/casillas2/deadline-cloud-for-blender/commit/4d0cda637d6f66604c86f341ab33d605e70ecdf3))
* adaptor client changes for windows (#47) ([`b69a0df`](https://github.com/casillas2/deadline-cloud-for-blender/commit/b69a0df940e5eab6631079dbb271e8b18aba4d1f))


## v0.1.1 (2024-02-22)

### Fix
* fix: create module dir if it doesn&#39;t exist in installation (#43)


## v0.1.0 (2024-02-21)

### Breaking
* feat!: initial new blender integration (#37)
