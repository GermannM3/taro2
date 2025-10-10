# Overview

This is a Telegram bot for Tarot readings in Russian, built with the aiogram framework. The bot provides various Tarot spreads including single-card readings, three-card spreads, five-card spreads, Celtic Cross (10 cards), and custom readings with 1-15 cards. The project includes a Flask-based keep-alive server running on port 5000 to maintain uptime.

## Recent Updates (October 10, 2025)

### Phase 1: Core Improvements
- **Security Enhancement**: Moved API token from hardcoded value to environment variable (TELEGRAM_BOT_TOKEN)
- **Code Quality**: Fixed all LSP errors including duplicate function declarations and type checking issues
- **Localization**: Corrected Chinese characters to proper Russian text in card interpretations
- **Configuration**: Updated keep_alive.py to use port 5000, added dependencies to pyproject.toml
- **Deployment**: Configured for VM deployment with proper workflow setup
- **Cleanup**: Removed duplicate files and ensured proper project structure

### Phase 2: AI Integration (Latest - October 10, 2025)
- **Mistral AI Integration**: Added intelligent AI tarot reader "Кенга" powered by Mistral AI
- **Conversational Memory**: Implemented per-user context storage with automatic cleanup after 1 hour of inactivity
- **Smart Mention Detection**: Bot responds when "Кенга" or "Kenga" is mentioned (any case, Cyrillic/Latin)
- **Context-Aware Responses**: AI remembers the last tarot reading and provides relevant interpretations
- **Group Chat Support**: Works in both private and group chats with individual user contexts
- **Memory Management**: Automatic context cleanup every 10 minutes to prevent disk overflow

### Phase 3: Dialog System & Card Fixes (Latest - October 10, 2025)
- **True Dialogue Mode**: After first mention of "Кенга", bot enters dialogue mode and responds to ALL messages
- **No Repeated Mentions**: Users can continue chatting without saying "Кенга" every time
- **/stop Command**: Users can end dialogue explicitly with /stop command
- **Auto-termination**: Dialogue automatically ends after 1 hour of inactivity
- **Fixed Tarot Cards**: Corrected Chinese characters (冒险→приключение) and English text (Generosity→щедрость)
- **Updated Welcome Message**: Added clear instructions for dialogue system usage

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
- **mistralai**: Mistral AI Python SDK for intelligent tarot interpretations

## Infrastructure
- **Deployment**: Configured for Replit Reserved VM deployment (continuous polling bot with background tasks)
- **Port Configuration**: Flask server on port 5000 for keep-alive monitoring
- **Deployment Type**: Reserved VM (not Autoscale) - supports polling mode and background cleanup tasks

## Telegram Integration
- **Platform**: Telegram Bot API
- **Authentication**: TELEGRAM_BOT_TOKEN stored in environment variables
- **Communication**: Long-polling mode with asyncio
- **AI Features**: MISTRAL_API_KEY for AI-powered tarot interpretations

## AI Tarot Reader Features
- **Name**: Кенга (Kenga) - AI Tarot Expert
- **Activation**: Mention "Кенга" or "Kenga" in any message (case-insensitive)
- **Dialogue Mode**: After first mention, bot responds to all subsequent messages without needing to mention "Кенга" again
- **Exit Dialogue**: Use /stop command or wait 1 hour for auto-termination
- **Personality**: Wise, empathetic tarot reader with practical approach
- **Memory**: Stores last reading and conversation history per user (up to 20 messages)
- **Context Retention**: 1 hour of inactivity before context is cleared
- **Model**: Mistral Small (cost-effective, fast responses)
- **Response Style**: 2-4 sentences, warm and philosophical but practical