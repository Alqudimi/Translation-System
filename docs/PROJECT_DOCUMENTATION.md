# Project documentation

## Overview

Translation-System is a Python translation service with source modules, tests, sample data, CSV import support, performance scripts, and separate deployment, developer, API, and Arabic README guides.

## Development workflow

Install the dependencies from `requirements.txt`, configure the service as described in the existing deployment guide, run the test suite, and use the sample data to verify request and response behavior.

## API maintenance

Keep request schemas, supported languages, error responses, authentication, rate limits, and provider configuration synchronized between `README.md`, `api_documentation.md`, and the implementation. Do not log sensitive source text or provider credentials.
