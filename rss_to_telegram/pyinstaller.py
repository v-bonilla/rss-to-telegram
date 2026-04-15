import PyInstaller.__main__
import os
import sys
from pathlib import Path

HERE = Path(__file__).parent.absolute()
path_to_main = str(HERE / "rss_to_telegram_bot.py")


def install():
    """
    Build the application with PyInstaller.
    
    Environment variables can be used to customize the configuration at build time.
    Example:
    TELEGRAM_TOKEN=your-token python -m rss_to_telegram.pyinstaller
    """
    print("Building RSS to Telegram bot with PyInstaller...")
    print("Any environment variables set will be included in the configuration.")
    
    # List of recognized configuration environment variables
    config_vars = [
        "TELEGRAM_TOKEN", "TELEGRAM_CHAT_ID", 
        "RSS_FEED_URLS", "RSS_POLL_INTERVAL",
        "TRUTH_SOCIAL_USERS", "TRUTH_SOCIAL_POLL_INTERVAL", "TRUTH_SOCIAL_LOOKBACK_SECONDS",
        "TRUTHSOCIAL_USERNAME", "TRUTHSOCIAL_PASSWORD",
        "LOG_DIRECTORY", "LOG_LEVEL", "LOG_BACKUP_COUNT", 
        "MESSAGE_SERVICE_SLEEP_INTERVAL"
    ]
    
    # Display current environment configuration
    print("\nCurrent configuration from environment:")
    for var in config_vars:
        if var in os.environ:
            # Mask password output for security
            if var == "TRUTHSOCIAL_PASSWORD" and os.environ.get(var):
                print(f"{var}=********")
            else:
                print(f"{var}={os.environ[var]}")
    
    # Build arguments for PyInstaller
    args = [
        path_to_main,
        "--onefile",
        "--name", "rss_to_telegram_bot",
        # "--windowed",  # Uncomment for GUI applications
    ]
    
    PyInstaller.__main__.run(args)
    
    print("\nBuild complete! You can find the executable in the 'dist' directory.")
    print("See CONFIG.md for information on how to configure the application.")


if __name__ == "__main__":
    install()
