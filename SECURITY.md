# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |

## Reporting a Vulnerability

We take security seriously. If you discover a security vulnerability, please follow these steps:

1. **Do not** open a public issue
2. Email security details to: security@example.com
3. Include:
   - Description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

## Response Timeline

- **Acknowledgment**: Within 48 hours
- **Initial Assessment**: Within 1 week  
- **Resolution**: Within 30 days
- **Public Disclosure**: After fix is released

## Security Features

AgenticSentryKit includes several security features:

- **Deterministic Analysis**: No external network calls by default
- **Data Redaction**: Automatic PII/sensitive data masking
- **Policy Enforcement**: Configurable security gates
- **Audit Trail**: Complete finding history and evidence

## Security Best Practices

1. **Keep Dependencies Updated**: Regularly update all dependencies
2. **Use Policy Gates**: Enable appropriate severity thresholds
3. **Review Findings**: Regularly review and act on security findings
4. **Monitor Metrics**: Use observability features for security monitoring
5. **Secure Configuration**: Protect policy files and API keys

## Third-Party Dependencies

We maintain a Software Bill of Materials (SBOM) for all releases. Review dependencies for known vulnerabilities using:

```bash
pip install safety
safety check
```

## Contact

For security-related questions or concerns:
- Email: security@example.com
- PGP Key: [Available on request]
