# Security Policy

## Supported Versions

Currently, we support the following versions with security updates:

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |

## Reporting a Vulnerability

We take the security of IndiaAQI-Forecast seriously. If you believe you have found a security vulnerability, please report it to us as described below.

### Where to Report

**Please do NOT report security vulnerabilities through public GitHub issues.**

Instead, please report them via email to: sparsh@example.com

### What to Include

Please include the following information in your report:

* Type of issue (e.g., buffer overflow, SQL injection, cross-site scripting, etc.)
* Full paths of source file(s) related to the manifestation of the issue
* The location of the affected source code (tag/branch/commit or direct URL)
* Any special configuration required to reproduce the issue
* Step-by-step instructions to reproduce the issue
* Proof-of-concept or exploit code (if possible)
* Impact of the issue, including how an attacker might exploit it

### What to Expect

* You will receive a response within 48 hours acknowledging your report
* We will investigate the issue and provide an estimated timeline for a fix
* We will notify you when the issue has been resolved
* We will credit you in our security advisories (unless you prefer to remain anonymous)

### Security Best Practices

When using this project:

1. **Never commit API keys or credentials to the repository**
   - Use `.env` files (which are gitignored)
   - Use environment variables in production

2. **Keep dependencies updated**
   - Regularly run `pip install -r requirements.txt --upgrade`
   - Monitor for security advisories

3. **Validate all input data**
   - Use the provided data validation scripts
   - Sanitize user inputs

4. **Use HTTPS for all API calls**
   - All external API calls should use HTTPS
   - Verify SSL certificates

5. **Limit data exposure**
   - Don't expose raw data publicly
   - Use aggregated statistics where possible

## Known Security Considerations

### API Keys
This project requires API keys for:
- WAQI API
- Kaggle API
- OpenAQ API (optional)

Always store these in `.env` files and never commit them to version control.

### Data Privacy
The project processes air quality data which may be sensitive. Ensure compliance with local data protection regulations.

## Security Updates

Security updates will be released as patch versions and announced via:
- GitHub Security Advisories
- Release notes
- Email notifications to maintainers

Thank you for helping keep IndiaAQI-Forecast secure!
