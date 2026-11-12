import requests
from jose import jwt
from jose.exceptions import JWTError
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# Microsoft Entra application configuration
TENANT_ID = "8a1a4833-fafc-4d10-b60b-38d28cd7c21a"
CLIENT_ID = "8989d510-753a-484e-aace-b9094acf917a"

# Microsoft authentication endpoints
AUTHORITY = f"https://login.microsoftonline.com/common"
OPENID_CONFIG_URL = f"{AUTHORITY}/v2.0/.well-known/openid-configuration"

# Require a bearer token in API requests
security = HTTPBearer()

def verify_microsoft_token(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) :
    token = credentials.credentials

    try:
        # Retrieve Microsoft's OpenID configuration
        response = requests.get(OPENID_CONFIG_URL, timeout = 10)
        response.raise_for_status()
        openid_config = response.json()

        # Retrieve Microsoft's public signing keys
        jwks_response = requests.get(
            openid_config['jwks_uri'],
            timeout = 10
        )
        jwks_response.raise_for_status()
        jwks = jwks_response.json()

        # Identify the key used to sign this token
        unverified_header = jwt.get_unverified_header(token)
        signing_key = next(
            (
                key for key in jwks["keys"]
                if key["kid"] == unverified_header["kid"]
            ),
            None
        )

        if signing_key is None:
            raise HTTPException(
                status_code = 401,
                detail = "Unable to verify Microsoft token."
            )

        # Validate the token signature and audience
        claims = jwt.decode(
            token,
            signing_key,
            algorithms = ["RS256"],
            audience = CLIENT_ID,
            options = {"verify_iss": False}
        )

        # Verify the token issuer matches its tenant
        tenant_id = claims.get("tid")
        expected_issuer = (
            f"https://login.microsoftonline.com/{tenant_id}/v2.0"
        )

        if claims.get("iss") != expected_issuer:
            raise HTTPException(
                status_code = 401,
                detail = "Invalid token issuer."
            )

        return claims

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code = 401,
            detail = "Microsoft authentication failed."
        )