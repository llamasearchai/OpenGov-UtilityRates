# Security Policy

## Supported Versions

We take security seriously and actively maintain security updates for the following versions:

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

If you discover a security vulnerability in OpenRates, please help us by reporting it responsibly.

### How to Report

1. **Do not** create a public GitHub issue for the vulnerability
2. Email security concerns to: security@opengovrates.com
3. Include detailed information about:
   - The vulnerability description
   - Steps to reproduce
   - Potential impact
   - Any suggested fixes

### What to Expect

- **Acknowledgment**: We'll acknowledge receipt within 48 hours
- **Investigation**: We'll investigate and provide regular updates
- **Resolution**: We'll work on a fix and coordinate disclosure
- **Credit**: We'll credit you in the security advisory (if desired)

## Security Best Practices

### For Users
- Keep dependencies updated
- Use strong, unique passwords
- Enable two-factor authentication
- Regularly review access logs
- Use HTTPS in production

### For Contributors
- Run security scans before committing
- Follow secure coding practices
- Validate all inputs
- Use parameterized queries
- Implement proper authentication

## Security Updates

Security updates will be released as patch versions with the following naming convention:
- `1.0.x` for security patches
- `1.x.0` for minor features
- `x.0.0` for major releases

## Known Security Considerations

- API keys should be rotated regularly
- Database credentials should use least privilege
- File uploads are restricted to safe types
- Rate limiting is implemented on all endpoints
- Input validation prevents injection attacks

## Contact

For security-related questions or concerns:
- Email: security@opengovrates.com
- PGP Key: [Link to PGP key if available]