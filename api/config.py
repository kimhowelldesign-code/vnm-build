"""
API Configuration
Centralized configuration management for the VetNearMe Content API
"""
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """
    Application settings loaded from environment variables
    """

    # API Configuration
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", 8080))
    API_RELOAD: bool = os.getenv("API_RELOAD", "true").lower() == "true"
    API_LOG_LEVEL: str = os.getenv("API_LOG_LEVEL", "info")

    # Security
    API_SECRET_KEY: str = os.getenv("API_SECRET_KEY", "development-secret-key-change-in-production")
    MAKE_API_KEY: Optional[str] = os.getenv("MAKE_API_KEY")

    # Pinecone Configuration
    PINECONE_API_KEY: Optional[str] = os.getenv("PINECONE_API_KEY")
    PINECONE_ENVIRONMENT: str = os.getenv("PINECONE_ENVIRONMENT", "us-east-1-aws")
    PINECONE_INDEX_NAME: str = os.getenv("PINECONE_INDEX_NAME", "vetnearme-content")

    # OpenAI Configuration
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")

    # Database Configuration
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///database/vetnearme.db")

    # Redis Configuration
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    REDIS_TTL: int = int(os.getenv("REDIS_TTL", 3600))

    # WordPress Configuration
    WORDPRESS_URL: str = os.getenv("WORDPRESS_URL", "https://vetnearme.ai")
    WORDPRESS_USERNAME: Optional[str] = os.getenv("WORDPRESS_USERNAME")
    WORDPRESS_PASSWORD: Optional[str] = os.getenv("WORDPRESS_PASSWORD")
    WORDPRESS_XMLRPC_URL: str = os.getenv("WORDPRESS_XMLRPC_URL", "https://vetnearme.ai/xmlrpc.php")

    # Make.com Webhooks
    MAKE_WEBHOOK_URL: Optional[str] = os.getenv("MAKE_WEBHOOK_URL")
    MAKE_SUCCESS_WEBHOOK: Optional[str] = os.getenv("MAKE_SUCCESS_WEBHOOK")
    MAKE_ERROR_WEBHOOK: Optional[str] = os.getenv("MAKE_ERROR_WEBHOOK")

    # Content Strategy Thresholds
    SIMILARITY_THRESHOLD_REUSE: float = float(os.getenv("SIMILARITY_THRESHOLD_REUSE", 0.85))
    SIMILARITY_THRESHOLD_LOCALIZE: float = float(os.getenv("SIMILARITY_THRESHOLD_LOCALIZE", 0.60))
    MAX_CONTENT_AGE_DAYS: int = int(os.getenv("MAX_CONTENT_AGE_DAYS", 60))
    MIN_PERFORMANCE_SCORE: float = float(os.getenv("MIN_PERFORMANCE_SCORE", 0.7))

    # Feature Flags
    ENABLE_CACHING: bool = os.getenv("ENABLE_CACHING", "true").lower() == "true"
    ENABLE_METRICS: bool = os.getenv("ENABLE_METRICS", "true").lower() == "true"
    ENABLE_AUTO_REFRESH: bool = os.getenv("ENABLE_AUTO_REFRESH", "true").lower() == "true"

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", 60))
    RATE_LIMIT_PER_HOUR: int = int(os.getenv("RATE_LIMIT_PER_HOUR", 1000))

    # Development Settings
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    @classmethod
    def is_production(cls) -> bool:
        """Check if running in production environment"""
        return cls.ENVIRONMENT.lower() == "production"

    @classmethod
    def is_development(cls) -> bool:
        """Check if running in development environment"""
        return cls.ENVIRONMENT.lower() == "development"

    @classmethod
    def validate(cls) -> bool:
        """
        Validate that required settings are configured

        Returns:
            True if all required settings are valid
        """
        errors = []

        # Check critical settings in production
        if cls.is_production():
            if not cls.PINECONE_API_KEY or cls.PINECONE_API_KEY.startswith('your_'):
                errors.append("PINECONE_API_KEY must be configured in production")

            if not cls.MAKE_API_KEY or cls.MAKE_API_KEY.startswith('your_'):
                errors.append("MAKE_API_KEY must be configured in production")

            if cls.API_SECRET_KEY == "development-secret-key-change-in-production":
                errors.append("API_SECRET_KEY must be changed in production")

        if errors:
            print("⚠️  Configuration errors:")
            for error in errors:
                print(f"   - {error}")
            return False

        return True

    @classmethod
    def print_config(cls):
        """Print current configuration (hiding sensitive values)"""
        print("\n" + "=" * 60)
        print("VetNearMe Content API - Configuration")
        print("=" * 60)
        print(f"Environment: {cls.ENVIRONMENT}")
        print(f"API Host: {cls.API_HOST}:{cls.API_PORT}")
        print(f"Debug Mode: {cls.DEBUG}")
        print(f"Log Level: {cls.LOG_LEVEL}")
        print()
        print("Vector Database:")
        print(f"  Pinecone Index: {cls.PINECONE_INDEX_NAME}")
        print(f"  API Key: {'*' * 8 if cls.PINECONE_API_KEY else 'Not Set'}")
        print()
        print("Thresholds:")
        print(f"  Reuse Threshold: {cls.SIMILARITY_THRESHOLD_REUSE:.0%}")
        print(f"  Localize Threshold: {cls.SIMILARITY_THRESHOLD_LOCALIZE:.0%}")
        print(f"  Max Content Age: {cls.MAX_CONTENT_AGE_DAYS} days")
        print()
        print("Features:")
        print(f"  Caching: {'Enabled' if cls.ENABLE_CACHING else 'Disabled'}")
        print(f"  Metrics: {'Enabled' if cls.ENABLE_METRICS else 'Disabled'}")
        print(f"  Auto Refresh: {'Enabled' if cls.ENABLE_AUTO_REFRESH else 'Disabled'}")
        print("=" * 60 + "\n")


# Create global settings instance
settings = Settings()

# Validate configuration on import
if __name__ == "__main__":
    settings.print_config()
    if settings.validate():
        print("✅ Configuration is valid")
    else:
        print("❌ Configuration validation failed")
