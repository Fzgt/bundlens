# Security Policy

## Supported versions

bundlens is pre-1.0; fixes land on the latest released version.

| Version | Supported |
| ------- | --------- |
| 0.1.x   | ✅        |

## Reporting a vulnerability

Please **do not** open a public issue for security problems.

Use GitHub's private ["Report a vulnerability"](https://github.com/Fzgt/bundlens/security/advisories/new)
flow instead. Include a description, affected versions, and a reproduction if
you have one. You can expect an acknowledgement within a few days.

## Scope

bundlens reads bundler-generated JSON and writes reports. It does not execute
project code or make network requests. The most relevant risk is parsing
untrusted stats files, so reports about crashes or excessive memory use on
malformed input are in scope and welcome.
