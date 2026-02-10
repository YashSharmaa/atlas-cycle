# Security Policy

## Secrets Management

**CRITICAL**: This project requires API keys and other sensitive credentials to function.

### Rules

1. **Never commit secrets** to version control
2. **Always use environment variables** for sensitive data
3. **Use .env files locally** (they are gitignored)
4. **Provide .env.example** as a template
5. **Never log or print** API keys or credentials

### Environment Variables

Required environment variables must be set via:

- `.env` file for local development
- Environment variables in CI/CD systems
- Secure secret management in production

### Reporting Security Issues

If you discover a security vulnerability, please email the maintainers directly rather than using the public issue tracker.

## API Key Storage

- OpenAI API keys must be stored in `OPENAI_API_KEY` environment variable
- Azure/OpenRouter keys should follow provider-specific conventions
- Never hardcode keys in source code
- Use configuration management for key rotation

## Data Privacy

- User data and experimental results should be treated as sensitive
- Implement appropriate data retention policies
- Follow privacy best practices for any collected data
