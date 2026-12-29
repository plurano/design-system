# Releasing

A release is a file you can install: the design tokens, packed as `@lineamentum/tokens`. It is stored as a draft on GitHub, and a person publishes it. Nothing is sent to npm or another package registry.

Whether a release exists yet is on the [status page](../status.md).

## Make a release

1. **Set the version.** Change `version` in `tokens/package.json`, run `make test-tokens`, and merge the change into `main`.
2. **Push a tag.** Push a signed tag with the same version on `main`, for example `v0.1.0`. A tag such as `v0.1.0-rc.1` makes a pre-release. When tag and version differ, the build stops.
3. **Check the draft.** Open the draft on the releases page. Read the notes and look at the files.
4. **Publish it.** Publish the draft by hand.

## Files in the draft

- **The package** (`.tgz`): CSS files, JavaScript with types, the token sources, the README and the licence.
- **Two lists of what the package was built with** (CycloneDX and SPDX).
- **`checksums.txt`** with a signature, so that a changed file can be noticed. GitHub also stores a record of which build made the files.

Before the files are stored, the build installs the package in an empty project and reads one JavaScript and one CSS value from it.

## Try it without a release

Every push to `main` and every pull request that changes `tokens/`, `Makefile` or the release workflows runs the same build. You can also start the Release workflow by hand on GitHub. These runs have no signing rights and create no draft.
