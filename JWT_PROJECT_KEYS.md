# JWT-Based Project-Level API Keys

This document explains the enhanced project-level API key system that now uses JWT (JSON Web Tokens) for additional security.

## Overview

The project-level API key system has been enhanced to use JWT tokens instead of simple random strings. This provides several security benefits:

1. **Self-Contained Tokens**: JWT tokens contain all necessary information within the token itself
2. **Cryptographic Security**: Tokens are cryptographically signed to prevent tampering
3. **Expiration Management**: Built-in expiration handling with both standard and custom expiration
4. **Payload Information**: Tokens can carry additional metadata about the key

## How It Works

### Token Structure

JWT-based project API keys have the following structure:
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJrZXlfaWQiOiJLZXlJZCIsIm5hbWUiOiJLZXlOYW1lIiwiaWF0IjoxNTE2MjM5MDIyLCJleHAiOjE3OTExOTA4NjF9.signature
```

The token consists of three parts:
1. **Header**: Contains algorithm information (HS256)
2. **Payload**: Contains key information (key_id, name, timestamps)
3. **Signature**: Cryptographically signed portion for verification

### Payload Information

Each JWT token contains the following information:
```json
{
  "key_id": "Unique key identifier",
  "name": "Key name/description",
  "iat": "Issued at timestamp",
  "exp": "Expiration timestamp (1 year by default)",
  "custom_exp": "Custom expiration (if set)"
}
```

## Security Benefits

### 1. Tamper Detection
JWT tokens are cryptographically signed. Any modification to the token will invalidate the signature, making tampering detectable.

### 2. Self-Contained Information
All necessary information is contained within the token itself, eliminating the need for database lookups during initial validation.

### 3. Standardized Format
JWT is an industry-standard format with wide tooling support and well-tested implementations.

### 4. Expiration Handling
Built-in expiration management with both standard JWT expiration and custom expiration dates.

## API Endpoints

The API endpoints remain the same, but now work with JWT tokens:

### Create a Project API Key
```
POST /project-keys
```

**Request Body:**
```json
{
  "name": "My Project Key",
  "expires_in_days": 30
}
```

**Response:**
```json
{
  "name": "My Project Key",
  "key": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.xxxxxxx",
  "key_id": "PzPvJw782k0of2k_LpMCXg",
  "created_at": "2023-01-01T00:00:00",
  "expires_at": "2023-01-31T00:00:00"
}
```

### Validate a Project API Key
```
POST /project-keys/validate
```

**Headers:**
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.xxxxxxx
```

**Response:**
```json
{
  "valid": true,
  "name": "My Project Key",
  "key_id": "PzPvJw782k0of2k_LpMCXg",
  "expires_at": "2023-01-31T00:00:00"
}
```

## Implementation Details

### Secret Key Management
The JWT signing uses a secret key that is:
1. Generated randomly if not provided in environment variables
2. Configurable via `JWT_SECRET_KEY` environment variable
3. Stored securely in production environments

### Algorithm
The implementation uses HS256 (HMAC with SHA-256) algorithm for signing tokens.

### Expiration
- Default token expiration: 1 year
- Custom expiration: Configurable via `expires_in_days` parameter

## Usage Examples

### Creating a Project Key
```bash
curl -X POST http://localhost:8000/project-keys \
  -H "Content-Type: application/json" \
  -d '{"name": "My Project Key", "expires_in_days": 30}'
```

### Validating a Project Key
```bash
curl -X POST http://localhost:8000/project-keys/validate \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.xxxxxxx"
```

### Using with Python
```python
from src.api.client import backend_client

# Create a new project key
new_key = backend_client.create_project_key("My Integration Project", 30)

# Validate a project key
validation = backend_client.validate_project_key("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.xxxxxxx")
```

## Security Considerations

### 1. Secret Key Protection
- Ensure `JWT_SECRET_KEY` environment variable is properly secured
- Use a strong, randomly generated secret key in production
- Rotate secret keys periodically

### 2. Token Exposure
- JWT tokens are not encrypted, only signed
- Do not include sensitive information in the token payload
- Use HTTPS in production to prevent token interception

### 3. Token Storage
- Store tokens securely in applications that use them
- Consider token expiration when designing application workflows
- Implement token refresh mechanisms for long-running applications

## Migration from Previous Version

If you were using the previous version of project keys:
1. Existing keys will no longer work and need to be regenerated
2. Applications using project keys need to be updated to handle JWT tokens
3. The API endpoints remain the same, but the token format has changed

## Best Practices

1. **Token Rotation**: Regularly rotate project keys
2. **Expiration**: Set appropriate expiration dates for keys
3. **Naming**: Use descriptive names for your keys
4. **Storage**: Store keys securely in environment variables or secure vaults
5. **Validation**: Always validate keys before processing requests
6. **Monitoring**: Monitor key usage and detect anomalous patterns

The JWT-based project-level API key system provides enhanced security while maintaining ease of use and compatibility with existing workflows.