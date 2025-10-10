# Overview

This is a Telegram bot for Tarot readings in Russian, built with the aiogram framework. The bot provides various Tarot spreads including single-card readings, three-card spreads, five-card spreads, Celtic Cross (10 cards), and custom readings with 1-15 cards. The project includes a Flask-based keep-alive server running on port 5000 to maintain uptime.

## Recent Updates (October 10, 2025)
- **Security Enhancement**: Moved API token from hardcoded value to environment variable (TELEGRAM_BOT_TOKEN)
- **Code Quality**: Fixed all LSP errors including duplicate function declarations and type checking issues
- **Localization**: Corrected Chinese characters to proper Russian text in card interpretations
- **Configuration**: Updated keep_alive.py to use port 5000, added dependencies to pyproject.toml
- **Deployment**: Configured for VM deployment with proper workflow setup
- **Cleanup**: Removed duplicate files and ensured proper project structure

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Bot Framework
- **Technology**: aiogram (async Telegram Bot API framework)
- **Rationale**: Modern, asynchronous Python framework for building Telegram bots with clean API design
- **Note**: The requirements.txt shows commented-out alternatives (pyTelegramBotAPI/telebot), suggesting aiogram was chosen for its async capabilities and better performance

## Keep-Alive Mechanism
- **Component**: Flask web server running on separate thread
- **Purpose**: Provides an HTTP endpoint that can be pinged to prevent the application from sleeping on cloud platforms
- **Implementation**: Threaded execution to run Flask server alongside the main bot process
- **Endpoint**: GET / returns "I'm alive" status message on port 5000

## Architecture Pattern
- **Pattern**: Multi-threaded application with separation of concerns
- **Main Thread**: Telegram bot operations (aiogram event loop)
- **Background Thread**: Flask HTTP server for health checks
- **Pros**: Simple, effective for basic uptime requirements
- **Cons**: Not suitable for high-traffic scenarios; basic health monitoring only

## Commented Dependencies
The requirements.txt includes several commented-out libraries that indicate potential future features or explored alternatives:
- **ML/AI Libraries** (torch, transformers): Suggests potential for AI-powered bot features
- **Image Processing** (pillow): Indicates possible image manipulation capabilities
- **Alternative Bot Frameworks** (pyTelegramBotAPI, telebot): Show framework evaluation history

# External Dependencies

## Core Dependencies
- **aiogram**: Telegram Bot API framework for bot functionality
- **Flask**: Lightweight web framework for keep-alive server
- **requests**: HTTP library for making external API calls

## Infrastructure
- **Deployment**: Designed for cloud platforms requiring periodic HTTP pings (e.g., Replit, Heroku free tier)
- **Port Configuration**: Flask server bound to 0.0.0.0:5000 for external accessibility

## Telegram Integration
- **Platform**: Telegram Bot API
- **Authentication**: Requires bot token (not present in repository, likely stored as environment variable)
- **Communication**: Webhook or long-polling mode (implementation not visible in provided files)