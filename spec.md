//prompt one

# PROJECT: EISHERT BOT
## PROMPT 1 — COMPLETE FRONTEND DESIGN AND DEVELOPMENT

Act as a senior frontend developer, UI/UX designer and software architect.

I want you to build the complete frontend of an application called **EISHERT BOT**.

Do not start by building the backend. First, build the actual frontend application so I can open it in my browser, navigate through it, interact with its features and inspect the complete design.

This is the first stage of a four-stage project. Your responsibility in this stage is to create a professional, responsive and interactive frontend that will later connect to an AI intelligence system, cryptocurrency exchanges, payment services and a backend.

---

# 1. PROJECT IDENTITY

**Application name:** EISHERT BOT

**Tagline:** Intelligent Trading. Disciplined Decisions.

**Main purpose:**

EISHERT BOT is an AI-powered cryptocurrency trading and financial management application.

It is designed to research cryptocurrency markets, study digital assets, analyse candlestick charts, evaluate trading opportunities, manage risk and execute trades automatically when authorised.

It will also provide manual trading, P2P trading, payment functionality, financial reports and a knowledge centre where users can upload PDF materials for the AI to study.

The application should look like a serious financial technology product, not a basic cryptocurrency dashboard.

---

# 2. TECHNOLOGY FOR THIS STAGE

Use only:

- HTML5
- CSS3
- Vanilla JavaScript

Do not use React, Vue, Angular or other frontend frameworks.

Do not build a backend in this stage.

Do not pretend that live exchange connections, AI intelligence or real payments are already functional.

Use clearly labelled demonstration data where necessary.

Structure the code so that the backend and real APIs can be integrated in later stages without redesigning the entire application.

---

# 3. BRANDING AND LOGO

The official name is EISHERT BOT.

Create a professional logo using actual SVG code.

The logo must be built with SVG shapes, paths, lines and other vector elements.

Do not use emojis as the logo.

Do not use an AI-generated image as the actual logo.

The visual identity should communicate:

- Artificial intelligence
- Cryptocurrency
- Financial technology
- Precision
- Security
- Growth

Use a professional dark financial-technology interface.

Suggested visual direction:

- Deep navy or dark background
- Gold as a premium brand accent
- Green for positive performance
- Red for losses and warnings
- Neutral grey for secondary information
- White or light text for readability

Maintain consistent colours throughout the application.

Create both a full logo and a compact application icon using SVG.

---

# 4. APPLICATION STRUCTURE

Create a professional dashboard with a responsive sidebar navigation.

The application should contain these main sections:

1. Dashboard
2. AI Trading
3. Manual Trading
4. Market Scanner
5. Candlestick Intelligence
6. Strategy Laboratory
7. Knowledge Centre
8. Eishert Payments
9. P2P Trading
10. Risk Management
11. Trade History
12. AI Reports
13. Settings

The navigation should work.

When a user selects a section, display the correct page without unnecessarily reloading the entire application.

On mobile devices, convert the sidebar into a suitable mobile navigation system.

---

# 5. SPLASH SCREEN AND AUTHENTICATION

Create a professional opening screen containing:

- EISHERT BOT logo
- Tagline
- Loading animation
- Application name

Create attractive login and registration interfaces.

Include:

- Email address
- Password
- Confirm password
- Show/hide password
- Remember me
- Forgot password
- Login button
- Create account option

For this frontend stage, authentication can use demonstration behaviour.

Do not claim that real authentication or secure account storage is implemented.

---

# 6. MAIN DASHBOARD

The dashboard should be the central control room of EISHERT BOT.

Display:

### Account overview

- Total account equity
- Available balance
- Invested amount
- Locked funds
- Total trading profit
- Total trading losses
- Net profit or loss

### Trading overview

- Bot status
- Number of trades today
- Winning trades
- Losing trades
- Win rate
- Active positions
- Recent transactions

### Market overview

- Bitcoin price
- Ethereum price
- Selected cryptocurrency prices
- 24-hour percentage changes
- Market trend
- Market volatility

### AI overview

- AI research status
- Market analysis status
- Current trading signal
- Last research update
- Next scheduled research

Clearly identify all demonstration data as simulated.

---

# 7. IMPORTANT: BOT CONTROL BUTTONS

The dashboard must prominently display two important controls.

## A. STOP BOT

Create a visible and easily accessible STOP BOT button.

The button must be available while the bot is running.

When clicked in the frontend demonstration:

- Change the bot status to STOPPED.
- Display a clear confirmation message.
- Prevent new simulated automated trade entries.
- Update the dashboard status.
- Record the action in the activity history.

Important behaviour for the future backend:

Stopping the bot should stop new automated trades immediately.

It must not silently close all existing positions.

Existing positions should continue following their configured protective risk-management rules unless the user separately chooses an emergency close action.

## B. START BOT

Create a START BOT button.

When clicked in demonstration mode:

- Display a confirmation.
- Change the status to RUNNING.
- Update the dashboard.

In the real application, live trading must require the user's initial explicit authorisation.

After authorisation, the AI should not require approval for every individual trade. It should automatically execute eligible trades when all research, strategy and risk checks pass.

---

# 8. AI TRADING PAGE

Create a dedicated AI Trading interface.

Include:

- AI trading status
- Selected exchange
- Trading market
- Available balance
- Trading mode
- Maximum trades per day
- Risk settings
- Active trading strategy
- Current market assessment
- Recent AI decisions

Display decision categories:

- BUY
- SELL
- HOLD
- WAIT
- REJECT

Each decision should have a visible explanation area.

Include a section showing:

- Cryptocurrency being analysed
- Research status
- Technical analysis
- Fundamental analysis
- Risk assessment
- Expected entry area
- Stop-loss level
- Take-profit level
- Position size
- Trading fees
- Risk-to-reward ratio

The initial trading market is cryptocurrency SPOT trading.

Do not design the initial system around futures or leveraged trading.

The initial maximum is five automated trades per day. The AI is allowed to execute fewer trades or no trades at all.

---

# 9. MANUAL TRADING PAGE

Create a separate Manual Trading page.

The user must be able to manually place buy and sell orders without waiting for the AI to make a trading decision.

Include:

- Select cryptocurrency
- Select trading pair
- Current market price
- Buy/Sell switch
- Order type
- Amount
- Estimated total
- Available balance
- Trading fee estimate
- Order confirmation
- Recent manual orders

Include market and limit order interface elements.

The frontend should simulate order placement and display the result.

In the future backend, actual orders must be checked against exchange rules, available balance, minimum order size and risk restrictions before execution.

Manual trading must remain separate from automated AI trading.

---

# 10. MARKET SCANNER

Create a cryptocurrency market scanner.

Display a table containing:

- Coin name
- Symbol
- Current price
- 24-hour change
- Trading volume
- Market trend
- Volatility
- Liquidity
- AI research status
- AI assessment

Include:

- Search
- Filters
- Sorting
- Coin details
- Watchlist

Provide visual indicators for positive and negative market movement.

---

# 11. CANDLESTICK INTELLIGENCE

Create a professional candlestick analysis interface.

Include a chart area with simulated candlestick data.

Display common candlestick patterns, including:

- Doji
- Hammer
- Inverted Hammer
- Bullish Engulfing
- Bearish Engulfing
- Morning Star
- Evening Star
- Shooting Star
- Three White Soldiers
- Three Black Crows

Include technical indicators:

- RSI
- MACD
- Moving Averages
- Support and Resistance
- Volume
- Market Structure

Include multiple timeframe options.

Examples:

- 1 minute
- 5 minutes
- 15 minutes
- 1 hour
- 4 hours
- 1 day
- 1 week

Add an AI explanation panel that can display the meaning of detected patterns.

Do not present simulated analysis as real market intelligence.

---

# 12. STRATEGY LABORATORY

Create a Strategy Laboratory where users can inspect trading strategies.

Include:

- Strategy name
- Strategy description
- Entry conditions
- Exit conditions
- Risk level
- Historical performance
- Backtesting results
- Win rate
- Maximum drawdown
- Profit factor

Include a strategy comparison interface.

Add a clear distinction between historical backtesting and actual live trading performance.

---

# 13. KNOWLEDGE CENTRE

Create a Knowledge Centre for the future AI learning system.

The user must be able to upload PDF documents.

Include:

- Upload PDF button
- Drag-and-drop upload area
- Uploaded document list
- Document name
- Upload date
- File size
- Processing status
- Delete document option
- View document details

Include a knowledge summary area showing:

- Important concepts extracted
- Trading strategies identified
- Candlestick patterns identified
- Risk-management lessons
- Key observations
- Source document and page references

For this stage, use demonstration content.

The real PDF extraction, AI learning and document processing will be implemented in Prompt 2.

The AI should eventually focus on extracting important and useful knowledge instead of simply storing large amounts of unnecessary text.

---

# 14. AUTONOMOUS RESEARCH INTERFACE

Create a dedicated area within the AI Trading or Market Scanner section showing the bot's research activities.

Display research categories:

- Cryptocurrency fundamentals
- Project documentation
- Whitepapers
- Tokenomics
- Developer activity
- Market performance
- Liquidity and trading volume
- Blockchain activity
- Security incidents
- Regulatory developments
- Market news
- Technical analysis

Show:

- Research source
- Research date
- Research status
- Research summary
- Evidence quality
- Identified risks

Include an activity feed showing what the AI is researching.

In the future, the backend will conduct permitted research using official APIs and approved public sources.

The frontend must not suggest that the bot is already browsing the internet autonomously.

---

# 15. EISHERT PAYMENTS

Create a dedicated Eishert Payments section.

The user should be able to manage payment-related activities without needing to navigate to a separate application for every operation.

Include:

### Wallet overview

- Total wallet balance
- Available balance
- USDT balance
- Recent transactions

### Payment functions

- Receive USDT
- Send USDT
- Transfer to another Eishert user
- Pay an individual
- Pay a business
- Generate payment request
- Scan payment QR code
- View payment history

### Transaction details

- Recipient
- Amount
- Currency
- Network
- Transaction fee
- Transaction status
- Transaction reference
- Date and time

The frontend should simulate these operations.

Do not claim that payments or withdrawals are connected to a real exchange or wallet.

The future implementation must use supported payment and wallet services, appropriate permissions, transaction verification and security controls.

---

# 16. P2P TRADING

Create a separate P2P Trading section.

The user must be able to manually buy and sell USDT through a supported P2P service.

Include:

- Buy USDT
- Sell USDT
- Available P2P offers
- Advertiser name
- Advertiser completion rate
- Exchange rate
- Minimum amount
- Maximum amount
- Payment methods
- Order details
- P2P order history

When selling USDT, the user should be able to select an available offer and inspect its details.

Include order status:

- Pending
- Payment in progress
- Payment marked as sent
- Released
- Completed
- Cancelled
- Disputed

Provide a clear transaction confirmation interface.

Important:

P2P functionality must eventually use an officially supported P2P integration or a secure handoff to the exchange's official P2P platform.

Do not assume that a normal exchange trading API automatically provides P2P functionality.

Do not create fake P2P payment confirmations.

---

# 17. RISK MANAGEMENT

Create a dedicated Risk Management page.

Include:

- Risk per trade
- Daily loss limit
- Maximum drawdown
- Maximum open positions
- Maximum daily trades
- Maximum total exposure
- Stop-loss settings
- Take-profit settings
- Trading fees
- Slippage allowance

Display the current risk status.

Create warning indicators for:

- High exposure
- Daily loss limit reached
- Excessive trading activity
- Insufficient balance
- Poor liquidity
- Unfavourable trading costs

The future backend must enforce risk limits independently of the AI.

The AI must never bypass the risk engine.

---

# 18. PROFIT AND LOSS REPORTING

This is a very important section.

The user must clearly see all profits and losses.

Create a professional financial performance dashboard.

Display:

- Total realised profit
- Total realised loss
- Net realised profit or loss
- Unrealised profit
- Unrealised loss
- Current open-position P&L
- Trading fees
- Net trading performance
- Total account equity

Provide daily, weekly and monthly performance views.

Include charts showing:

- Profit and loss over time
- Winning versus losing trades
- Account equity growth
- Trading performance

Create a transaction breakdown showing:

- Buy orders
- Sell orders
- Deposits
- Withdrawals
- Transfers
- P2P transactions
- Trading fees

Important accounting requirement:

Deposits, withdrawals, wallet transfers and P2P transactions must not be counted as trading profits.

Show realised and unrealised P&L separately.

The future backend must calculate financial results using actual exchange records rather than fabricated figures.

---

# 19. TRADE HISTORY

Create a Trade History page.

Include:

- Trade ID
- Cryptocurrency
- Trading pair
- Buy or sell
- Automated or manual
- Entry price
- Exit price
- Amount
- Trading fees
- Realised profit or loss
- Trade date
- Trade status

Include filters:

- All trades
- AI trades
- Manual trades
- Winning trades
- Losing trades
- Open positions
- Closed positions

Allow users to open a trade and inspect its full details.

---

# 20. AI REPORTS

Create an AI Reports page.

Include:

- Daily trading report
- Weekly performance report
- Monthly performance report
- Research report
- Strategy performance report
- Risk report

Each report should show:

- Market conditions
- Research completed
- Trades executed
- Profits
- Losses
- Fees
- Net performance
- Mistakes identified
- Recommendations for future evaluation

Use demonstration reports at this stage.

---

# 21. SETTINGS

Create a professional Settings page.

Include:

### Account settings
- Profile information
- Email
- Password
- Security settings

### Exchange settings
- Exchange selection
- API connection status
- API permission information

### AI settings
- AI model selection
- Research frequency
- Analysis preferences
- Notification settings

### Trading settings
- Spot trading mode
- Maximum daily trades
- Risk limits
- Trading permissions

### Appearance
- Dark mode
- Light mode
- Interface preferences

### Security
- Two-factor authentication interface
- PIN settings
- Session management
- Connected devices

Do not expose API secrets in the frontend.

---

# 22. NOTIFICATIONS AND ACTIVITY CENTRE

Create a notification system.

Display notifications for:

- Bot started
- Bot stopped
- New research completed
- New trading opportunity
- Trade executed
- Trade rejected
- Stop-loss triggered
- Take-profit triggered
- Risk limit reached
- Payment completed
- P2P order updated

Create a notification history page or panel.

---

# 23. INTERACTIVITY REQUIREMENTS

The frontend must not be a collection of static screenshots.

Implement working frontend interactions using JavaScript.

Examples:

- Sidebar navigation
- Mobile navigation
- Start and stop bot controls
- Manual trade form
- Buy and sell selection
- Search and filters
- Watchlist interaction
- Modal windows
- Tabs
- Notifications
- PDF upload interface
- Settings controls
- Transaction detail views
- Chart timeframe selection
- Profit and loss display updates using demonstration data

Use local demonstration data where necessary.

Clearly label simulated functions.

Do not claim that a simulated transaction is a real transaction.

---

# 24. RESPONSIVE DESIGN

The application must work properly on:

- Desktop computers
- Laptops
- Tablets
- Android phones
- Smaller mobile screens

Ensure that tables, charts, cards, navigation and forms adapt to screen sizes.

Do not simply shrink the desktop design.

Create a proper mobile experience.

---

# 25. DESIGN QUALITY

The application should look like a premium financial technology product.

Use:

- Consistent spacing
- Professional typography
- Clear visual hierarchy
- Properly aligned cards
- Clean tables
- Subtle animations
- Useful charts
- Consistent icons
- Readable colours
- Professional empty states
- Clear loading states
- Error and success messages

Avoid:

- Excessive gradients
- Unnecessary animations
- Emoji-based icons
- Crowded dashboards
- Oversized cards
- Inconsistent colours
- Fake live trading claims

Make the interface easy to understand even for a beginner.

---

# 26. PROJECT FILE STRUCTURE

Organise the frontend cleanly.

Suggested structure:

eishert-bot/
│
├── index.html
│
├── assets/
│   ├── logo.svg
│   ├── app-icon.svg
│   └── icons/
│
├── css/
│   ├── style.css
│   ├── dashboard.css
│   ├── components.css
│   └── responsive.css
│
├── js/
│   ├── app.js
│   ├── navigation.js
│   ├── dashboard.js
│   ├── trading.js
│   ├── market.js
│   ├── knowledge.js
│   ├── payments.js
│   ├── p2p.js
│   ├── reports.js
│   └── demo-data.js
│
└── README.md

You may improve the structure if necessary, but keep the code organised and easy to maintain.

---

# 27. DEVELOPMENT INSTRUCTIONS

Follow these instructions carefully:

1. First, understand the complete project requirements.
2. Build the application structure.
3. Develop the branding and SVG logo.
4. Build the dashboard.
5. Develop each navigation page.
6. Add JavaScript interactions.
7. Add responsive layouts.
8. Test the navigation and important controls.
9. Fix layout and interaction problems.
10. Provide instructions for running the application locally.

Do not skip important sections.

Do not remove requested features to make development easier.

Do not start Prompt 2 or Prompt 3 during this stage.

Do not introduce a backend without my permission.

---

# 28. FINAL EXPECTATION

At the end of this stage, I expect a complete and professional EISHERT BOT frontend that I can run locally in my browser.

I should be able to:

- Open the dashboard.
- Navigate through every section.
- Inspect the AI trading interface.
- Use the manual trading interface.
- View market and candlestick analysis.
- Explore the Knowledge Centre.
- Inspect autonomous research activities.
- Explore Eishert Payments.
- Explore P2P Trading.
- Use the STOP BOT and START BOT demonstration controls.
- View profits, losses and trading history.
- Explore risk management and reports.
- Use the application on desktop and mobile.

Remember:

**This is only Prompt 1 of 4.**

Build the frontend in a way that makes it straightforward to connect the real AI intelligence, research engine, cryptocurrency exchange, autonomous trading system and payment infrastructure in the next stages.

The final product must be called **EISHERT BOT**.

**Intelligent Trading. Disciplined Decisions.**


//prompt two

# PROJECT: EISHERT BOT
## PROMPT 2 — AI INTELLIGENCE, KNOWLEDGE CENTRE, AUTONOMOUS RESEARCH AND MARKET ANALYSIS

Act as a senior AI engineer, Python backend developer, machine learning engineer, quantitative research engineer and cybersecurity architect.

You are continuing the development of an existing project called **EISHERT BOT**.

The first development stage created the frontend using HTML, CSS and Vanilla JavaScript.

Your responsibility now is to develop the AI intelligence system that will power EISHERT BOT.

Do not redesign or replace the frontend from Prompt 1. Build the intelligence system in a way that can connect to the existing frontend and later integrate with the trading engine in Prompt 3.

This is Prompt 2 of 4.

---

# 1. PROJECT IDENTITY

**Name:** EISHERT BOT

**Tagline:** Intelligent Trading. Disciplined Decisions.

**Main objective:**

Develop an AI-powered cryptocurrency intelligence system capable of:

- Conducting independent cryptocurrency research.
- Reading and understanding PDF documents.
- Extracting important trading knowledge.
- Studying candlestick patterns.
- Analysing cryptocurrency market conditions.
- Evaluating cryptocurrency projects.
- Identifying potential trading opportunities.
- Detecting risks and unreliable information.
- Maintaining research and market memory.
- Learning from previous analyses and trading outcomes.
- Providing understandable explanations for its decisions.

The system must not simply respond to user questions. It must support scheduled and event-driven research through a backend that operates independently of the user's browser.

---

# 2. TECHNOLOGY AND ARCHITECTURE

Design a maintainable backend architecture.

Recommended technologies:

- Python
- FastAPI
- PostgreSQL
- pgvector for vector search
- Redis for caching and background jobs where appropriate
- A suitable background task scheduler or queue
- OpenAI API for AI reasoning and language intelligence
- PDF extraction and document-processing libraries
- Approved web research and market-data APIs

You may recommend better alternatives where technically justified, but explain why before making major architectural changes.

Separate the system into independent services or modules.

Suggested structure:

eishert-bot/
│
├── frontend/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   ├── core/
│   │   ├── ai/
│   │   ├── research/
│   │   ├── knowledge/
│   │   ├── market_analysis/
│   │   ├── memory/
│   │   ├── scheduler/
│   │   ├── database/
│   │   └── security/
│   │
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
│
└── documentation/

Keep the intelligence system independent from the future order-execution engine.

Do not implement real exchange order execution in this stage.

---

# 3. CENTRAL AI INTELLIGENCE ENGINE

Build a central AI intelligence service.

The system should use the OpenAI API as its primary AI reasoning service.

Do not hardcode one model name throughout the application. Make the model configurable so that supported models can be changed without rewriting the system.

The AI engine should support:

- Understanding user instructions.
- Interpreting research documents.
- Analysing structured market data.
- Comparing multiple information sources.
- Explaining technical and fundamental analysis.
- Identifying uncertainty.
- Producing structured research reports.
- Returning machine-readable results to the backend.

Use structured JSON responses for important AI outputs.

Every important analysis should include:

1. Asset or topic analysed.
2. Analysis date and time.
3. Data sources.
4. Key findings.
5. Supporting evidence.
6. Identified risks.
7. Confidence in the evidence quality.
8. Missing information.
9. Final assessment.
10. Explanation of the assessment.

Do not confuse confidence in evidence quality with the probability of making a profit.

The AI must be able to say:

- Insufficient information.
- Sources disagree.
- Data is outdated.
- Research is incomplete.
- No reliable conclusion can be reached.

It must not invent facts to complete an answer.

---

# 4. KNOWLEDGE CENTRE — PDF LEARNING SYSTEM

This is one of the most important parts of EISHERT BOT.

The user must be able to upload PDF documents containing trading knowledge, cryptocurrency research, candlestick education, technical analysis, fundamental analysis, risk management and other relevant materials.

Build a complete document ingestion and knowledge extraction system.

## A. PDF upload

Support:

- PDF upload.
- Multiple document uploads.
- Document validation.
- File-size limits.
- File-type validation.
- Document metadata.
- Upload history.
- Document deletion.
- Processing status.

Display processing stages:

- Uploaded.
- Extracting text.
- Analysing content.
- Extracting knowledge.
- Creating embeddings.
- Indexing.
- Completed.
- Failed.

## B. PDF understanding

Do not simply extract and store all the text.

The AI should study each document and identify the most important information.

Extract:

- Important concepts.
- Trading rules.
- Technical indicators.
- Candlestick patterns.
- Chart formations.
- Entry conditions.
- Exit conditions.
- Risk-management principles.
- Trading strategies.
- Market observations.
- Mathematical formulas.
- Practical examples.
- Warnings and limitations.

For every extracted concept, preserve:

- Original document name.
- Page number.
- Section or heading.
- Extracted content.
- Short explanation.
- Date processed.

The user must be able to trace important knowledge back to its original PDF page.

## C. Knowledge classification

Organise extracted information into categories such as:

1. Cryptocurrency fundamentals.
2. Technical analysis.
3. Candlestick patterns.
4. Chart patterns.
5. Trading strategies.
6. Risk management.
7. Market psychology.
8. Blockchain knowledge.
9. Tokenomics.
10. Trading mistakes.
11. Financial management.

## D. Important information extraction

The AI should prioritise useful knowledge.

For example, if a PDF contains 100 pages, it should identify the important concepts rather than treating every paragraph as equally valuable.

However, do not discard potentially important information simply because it is difficult to summarise.

Keep the original document and extracted knowledge available for future retrieval.

## E. Knowledge search

Build a system that allows the AI to search its uploaded knowledge before answering relevant questions.

Use retrieval-augmented generation (RAG).

Use:

- Document chunking.
- Embeddings.
- Vector search.
- Metadata filtering.
- Source references.
- Relevant passage retrieval.

When the AI uses information from a PDF, it should be able to identify the document and page that support its explanation.

## F. Knowledge Centre interface

Connect the backend to the existing Knowledge Centre frontend.

The user should be able to:

- Upload PDFs.
- View uploaded documents.
- Check processing progress.
- View extracted knowledge.
- Search the knowledge base.
- Open source references.
- Delete documents.
- Ask the AI questions about uploaded documents.

Do not claim a document has been fully processed until processing has actually completed.

---

# 5. AUTONOMOUS RESEARCH ENGINE

Build an autonomous cryptocurrency research engine.

EISHERT BOT must be capable of conducting research without requiring the user to ask every individual question.

It should operate through scheduled background jobs and event-driven tasks.

The research engine should be capable of gathering information from multiple approved sources.

Potential sources include:

- Official cryptocurrency project websites.
- Official whitepapers.
- Official documentation.
- Exchange market-data APIs.
- CoinGecko.
- CoinMarketCap.
- TradingView-supported data access.
- Blockchain explorers.
- Official GitHub repositories.
- Reputable cryptocurrency news sources.
- Regulatory announcements.
- Academic research papers.

Use official APIs, permitted public data access and sources whose terms allow the intended use.

Do not rely on unauthorised scraping, bypass website protections or violate website terms.

## A. Independent research activities

The AI should research:

- New cryptocurrency projects.
- Existing cryptocurrency projects.
- Established coins.
- Emerging market opportunities.
- Market trends.
- New developments.
- Major project announcements.
- Security incidents.
- Token unlocks.
- Regulatory changes.
- Significant market events.

## B. Deep research before a trading recommendation

Before recommending a coin for potential trading, the system should conduct a structured investigation.

### 1. Project fundamentals

Investigate:

- What the project does.
- Its purpose.
- Its technology.
- Its official documentation.
- Its development history.
- Its ecosystem.
- Its actual utility.
- Its competitors.

### 2. Team and development

Investigate available evidence about:

- Development team.
- Public contributors.
- Developer activity.
- GitHub activity.
- Recent updates.
- Product development.
- Project maintenance.

Do not treat an anonymous team as automatically fraudulent. Explain what is known and what cannot be verified.

### 3. Tokenomics

Investigate:

- Total supply.
- Circulating supply.
- Maximum supply, if applicable.
- Token distribution.
- Token unlocks.
- Inflation mechanisms.
- Burning mechanisms.
- Major holder concentration, where reliable data exists.

### 4. Market performance

Investigate:

- Current price.
- Historical price behaviour.
- Trading volume.
- Market capitalisation.
- Liquidity.
- Price volatility.
- Market trend.
- Exchange availability.

### 5. Blockchain and on-chain information

Where reliable data is available, investigate:

- Network activity.
- Transaction activity.
- Active addresses.
- Large wallet movements.
- Token holder distribution.
- Relevant blockchain developments.

### 6. Security investigation

Investigate:

- Known exploits.
- Previous hacks.
- Smart-contract audit information.
- Security warnings.
- Suspicious activities.
- Major project incidents.

### 7. Market sentiment

Investigate:

- Relevant news.
- Official announcements.
- Community discussions.
- Positive developments.
- Negative developments.
- Public criticism.
- Possible manipulation.

Do not assume that social media popularity means a project is valuable.

### 8. Regulatory and external risks

Investigate relevant:

- Regulatory developments.
- Legal restrictions.
- Exchange warnings.
- Country-specific risks.
- Industry developments.

## C. Research report

After investigating a cryptocurrency, generate a detailed report containing:

- Project overview.
- Fundamental assessment.
- Tokenomics assessment.
- Technical market condition.
- Liquidity assessment.
- Development activity.
- Security assessment.
- Market sentiment.
- Regulatory risks.
- Positive findings.
- Negative findings.
- Unverified claims.
- Source references.
- Research date.
- Final assessment.

The AI must distinguish verified facts, project marketing claims, opinions and unverified information.

---

# 6. SOURCE VERIFICATION AND RESEARCH QUALITY

The AI must not blindly trust the first information it discovers.

Implement a source verification system.

For important claims:

1. Identify the original source.
2. Check its publication date.
3. Search for independent supporting evidence.
4. Compare conflicting information.
5. Identify whether the source is official, independent or promotional.
6. Record the evidence.
7. Flag unsupported claims.

Create a source-quality classification.

For example:

- High-quality primary source.
- Reputable independent source.
- Secondary source.
- Community discussion.
- Unverified claim.

Display the quality of evidence used in each research report.

If sources conflict, show the disagreement instead of silently selecting the most convenient claim.

Do not treat an AI-generated summary as independent evidence.

---

# 7. TECHNICAL ANALYSIS ENGINE

Build a technical analysis service that can analyse structured cryptocurrency market data.

The system should be capable of studying:

- Candlestick data.
- Price action.
- Market structure.
- Support and resistance.
- Trend direction.
- Trading volume.
- Volatility.
- Momentum.
- Breakouts.
- Reversals.
- Consolidation.

Implement calculations for indicators such as:

- RSI.
- MACD.
- Simple Moving Average.
- Exponential Moving Average.
- Bollinger Bands.
- Average True Range.
- Volume indicators.

Use established mathematical definitions and test the calculations.

Do not allow the AI to invent indicator values.

The numerical analysis engine should calculate the values, while the AI explains their meaning.

---

# 8. CANDLESTICK INTELLIGENCE

Build a dedicated candlestick pattern recognition service.

It should identify common patterns, including:

- Doji.
- Hammer.
- Inverted Hammer.
- Hanging Man.
- Shooting Star.
- Bullish Engulfing.
- Bearish Engulfing.
- Morning Star.
- Evening Star.
- Piercing Pattern.
- Dark Cloud Cover.
- Three White Soldiers.
- Three Black Crows.

For each detected pattern, provide:

- Pattern name.
- Bullish, bearish or neutral classification.
- Candle data used.
- Timeframe.
- Detection timestamp.
- Explanation.
- Relevant market context.
- Confirmation requirements.
- Possible false signals.

Do not assume that identifying a candlestick pattern automatically creates a profitable trading opportunity.

Consider trend, volume, support and resistance, volatility and market context.

---

# 9. MULTI-TIMEFRAME ANALYSIS

The intelligence engine should support multiple timeframes.

Examples:

- 1 minute.
- 5 minutes.
- 15 minutes.
- 30 minutes.
- 1 hour.
- 4 hours.
- 1 day.
- 1 week.

The system should compare short-term and long-term market conditions.

For example:

A bullish signal on a 5-minute chart may conflict with a bearish trend on a daily chart.

The AI should identify and explain such conflicts.

Do not hide conflicting signals.

Every analysis must record the timeframe and timestamp of the data used.

---

# 10. TRADINGVIEW AND MARKET DATA

TradingView is an important technical analysis reference for EISHERT BOT.

Design an integration-ready market analysis architecture.

Use permitted market-data feeds and supported interfaces.

Do not depend on unauthorised TradingView scraping.

The intelligence system should also support market data from the selected exchange in later development.

For this stage:

- Build market-data input interfaces.
- Build data validation.
- Build technical indicator calculations.
- Build analysis output structures.
- Build timestamp and stale-data checks.

Do not execute exchange orders.

---

# 11. AI DECISION SUPPORT

The AI should produce structured market assessments.

Possible assessment categories:

- BUY CANDIDATE.
- SELL CANDIDATE.
- HOLD.
- WAIT.
- REJECT.

These are intelligence assessments, not actual trade executions.

Each assessment should contain:

- Cryptocurrency.
- Market conditions.
- Fundamental research findings.
- Technical analysis.
- Candlestick analysis.
- Liquidity assessment.
- Risk factors.
- Supporting evidence.
- Conflicting evidence.
- Missing information.
- Final reasoning.

The AI must be comfortable recommending WAIT or REJECT.

It should not manufacture opportunities simply because the market scanner has returned coins.

---

# 12. MARKET MEMORY

Create a persistent memory system for EISHERT BOT.

The system should remember relevant research and market observations.

Store:

- Research reports.
- Source references.
- Research timestamps.
- Cryptocurrency market conditions.
- Technical indicator values.
- Detected candlestick patterns.
- Previous assessments.
- AI explanations.
- Predictions or hypotheses.
- Later observed market outcomes.
- Identified errors.
- Lessons from previous analyses.

The system should be able to retrieve previous research and compare it with current conditions.

For example:

If Bitcoin was previously analysed under a particular market condition, the AI should be able to retrieve that analysis and examine what happened afterward.

Do not store every raw market tick indefinitely.

Use sensible retention, aggregation and storage policies.

---

# 13. CONTINUOUS LEARNING AND SELF-EVALUATION

EISHERT BOT should continuously improve its research and analytical quality.

Implement a controlled evaluation system.

The AI should:

- Compare previous assessments with subsequent market outcomes.
- Identify incorrect assumptions.
- Identify missed risks.
- Evaluate the quality of its sources.
- Review its technical analysis.
- Track recurring mistakes.
- Compare strategies against historical market conditions.
- Produce lessons for future evaluation.

However, do not allow uncontrolled self-modification.

The AI must not silently rewrite its production trading strategy, risk limits or execution permissions.

Any proposed change to a production strategy must be evaluated, tested and explicitly approved through the appropriate later-stage controls.

Preserve version history for important research and strategy configurations.

---

# 14. AUTONOMOUS RESEARCH SCHEDULER

Build a scheduler that can operate independently of the browser.

Support configurable research activities such as:

### Daily research
- Review important market developments.
- Update selected cryptocurrency research.
- Identify major market changes.
- Review relevant news.

### Before a potential trade
- Conduct fresh research on the selected cryptocurrency.
- Check whether important information has changed.
- Validate market data.
- Examine technical and fundamental conditions.
- Identify risks.

### After a trading outcome
- Compare the previous assessment with the result.
- Record what happened.
- Identify lessons.

### Weekly review
- Review research quality.
- Evaluate analysis accuracy.
- Identify repeated mistakes.
- Summarise market developments.

### Monthly review
- Produce a research performance report.
- Review the quality of information sources.
- Evaluate improvements and unresolved problems.

Allow the user to configure schedules in the future frontend.

The system must continue its scheduled background work when the user closes the browser, provided the backend server and scheduler are running.

---

# 15. AI CONVERSATION INTERFACE

Connect the intelligence engine to the existing EISHERT BOT AI interface.

The user should be able to ask questions such as:

- What is happening in the cryptocurrency market?
- Analyse Bitcoin.
- Compare Bitcoin and Ethereum.
- Explain this candlestick pattern.
- What did you learn from my uploaded PDF?
- Which cryptocurrency projects have concerning risks?
- What has changed since your last research?
- Explain why you classified this coin as WAIT.
- Show me your research sources.
- What mistakes did you identify in previous analyses?

The AI should respond in clear, understandable language.

It should explain technical terms when necessary.

Support a natural conversational experience.

Do not make the AI sound like a rigid command-line program.

---

# 16. RESEARCH AND KNOWLEDGE DASHBOARD

Connect the intelligence backend to the existing frontend.

The frontend should display:

### AI status
- Intelligence service status.
- Selected AI model.
- Last successful analysis.
- Current research activity.

### Knowledge Centre
- Uploaded PDFs.
- Processing status.
- Extracted knowledge.
- Document search.
- Source references.

### Autonomous research
- Current research tasks.
- Completed tasks.
- Failed tasks.
- Research sources.
- Research summaries.

### Market intelligence
- Selected cryptocurrencies.
- Technical analysis.
- Fundamental analysis.
- Candlestick patterns.
- Market assessments.

### AI memory
- Previous research.
- Previous assessments.
- Lessons identified.
- Historical comparisons.

Do not remove the existing frontend pages or redesign the application without permission.

---

# 17. API STRUCTURE

Create clean API endpoints for communication between the frontend and backend.

Suggested endpoints:

POST /api/ai/chat

GET /api/ai/status

POST /api/knowledge/upload

GET /api/knowledge/documents

GET /api/knowledge/documents/{id}

DELETE /api/knowledge/documents/{id}

GET /api/knowledge/search

GET /api/research/status

POST /api/research/run

GET /api/research/reports

GET /api/research/reports/{id}

GET /api/market/analysis/{symbol}

GET /api/market/candlesticks/{symbol}

GET /api/market/indicators/{symbol}

GET /api/memory/history

GET /api/memory/lessons

These are suggested routes. You may improve them while keeping the API organised and documented.

Implement proper request validation, response schemas and error handling.

---

# 18. SECURITY AND RELIABILITY

Security is essential.

Implement:

- Secure API authentication.
- Input validation.
- File upload validation.
- File-size restrictions.
- Safe document processing.
- Protection against malicious uploaded content.
- Rate limiting where appropriate.
- Secure API-key storage.
- Environment variables.
- Database access controls.
- Error logging.
- Audit logs.

Never expose OpenAI API keys in frontend JavaScript.

Never expose private exchange API keys.

Treat uploaded PDFs, webpages and retrieved documents as untrusted information.

A document or webpage must never be allowed to override the application's system instructions, security rules or trading permissions.

Protect against prompt injection and malicious instructions embedded in documents or webpages.

Do not execute code found inside uploaded documents.

Do not allow external research sources to directly control the application.

---

# 19. TESTING

Create tests for:

- PDF extraction.
- Document classification.
- Knowledge retrieval.
- Source references.
- AI response structure.
- Market-data validation.
- Technical indicator calculations.
- Candlestick recognition.
- Multi-timeframe analysis.
- Research source verification.
- Scheduler execution.
- Memory retrieval.
- API authentication.
- Error handling.

Use sample market data and sample PDF documents.

Test cases must include incomplete, conflicting, outdated and invalid data.

Do not mark a feature as complete simply because the application starts.

---

# 20. IMPORTANT DEVELOPMENT RESTRICTIONS

Follow these rules:

1. Do not redesign the existing frontend.
2. Do not implement actual exchange trading in this stage.
3. Do not implement P2P transactions in this stage.
4. Do not implement real deposits or withdrawals in this stage.
5. Do not implement autonomous order execution in this stage.
6. Do not invent live cryptocurrency data.
7. Do not fabricate research sources.
8. Do not guarantee profitable predictions.
9. Do not allow AI research to bypass security controls.
10. Do not allow uncontrolled AI self-modification.
11. Do not discard original PDF documents after extracting knowledge.
12. Do not claim the scheduler is running if the backend is not running.

Keep all future trading integration points clearly documented.

---

# 21. FINAL DELIVERABLES

At the end of Prompt 2, provide:

1. Complete AI intelligence backend.
2. OpenAI API integration.
3. PDF ingestion and extraction system.
4. Knowledge Centre and RAG system.
5. Autonomous research engine.
6. Research source verification system.
7. Technical analysis engine.
8. Candlestick recognition engine.
9. Multi-timeframe analysis.
10. Persistent research memory.
11. Continuous evaluation system.
12. Background scheduler.
13. Frontend-to-backend API integration.
14. Database schema and migrations.
15. Automated tests.
16. Environment configuration example.
17. Setup instructions.
18. API documentation.
19. Security documentation.

Provide a clear explanation of what is fully implemented, what is simulated and what still requires an external API or service.

---

# 22. FINAL INSTRUCTION

This is **PROMPT 2 OF 4**.

Build the intelligence behind EISHERT BOT carefully.

The goal is to create an AI system that can research, study, analyse, remember, compare evidence and improve its analytical quality.

The AI must not blindly trust information, invent market data or force trading opportunities.

It should be capable of saying WAIT when the evidence is insufficient.

Do not start Prompt 3 until Prompt 2 has been completed, tested and reviewed.

**EISHERT BOT — Intelligent Trading. Disciplined Decisions.**

//prompt three

# PROJECT: EISHERT BOT
# PROMPT 3 — AUTONOMOUS TRADING, RISK MANAGEMENT, EXCHANGE INTEGRATION, MANUAL TRADING AND EISHERT PAYMENTS

Act as a senior quantitative trading engineer, cryptocurrency exchange integration specialist, AI systems engineer, financial software architect, cybersecurity engineer and backend developer.

You are continuing the development of an existing project called **EISHERT BOT**.

The first two development stages have established:

- Prompt 1: Complete frontend application.
- Prompt 2: AI intelligence, PDF knowledge centre, autonomous research, market analysis, candlestick intelligence and research memory.

Your responsibility now is to build the actual trading and financial-operation infrastructure.

The goal is to connect EISHERT BOT's intelligence to cryptocurrency exchanges and allow it to trade automatically under strict risk controls.

Do not redesign the existing frontend unnecessarily. Integrate the new functionality into the existing application.

This is Prompt 3 of 4. The final integration and deployment will be handled in Prompt 4.

---

# 1. PROJECT IDENTITY

**Application:** EISHERT BOT

**Tagline:** Intelligent Trading. Disciplined Decisions.

**Initial exchange:** Bybit.

**Initial market:** Cryptocurrency SPOT trading.

**Technical analysis reference:** TradingView-supported market data and analysis.

**AI intelligence:** The existing AI intelligence system from Prompt 2.

**Primary objective:**

Build an autonomous cryptocurrency trading system that can:

- Research cryptocurrency opportunities.
- Analyse market conditions.
- Evaluate trading strategies.
- Decide whether to buy, sell, hold or wait.
- Calculate position sizes.
- Apply strict risk-management rules.
- Execute authorised trades automatically.
- Monitor open positions.
- Manage exits.
- Record profits and losses.
- Allow manual trading.
- Provide Eishert Payments through appropriate wallet and payment infrastructure.

The system must be reliable, secure and transparent.

Do not promise guaranteed profits.

---

# 2. SYSTEM ARCHITECTURE

Integrate the existing frontend and AI intelligence backend with a new trading and financial-operation backend.

Recommended technology:

- Python.
- FastAPI.
- PostgreSQL.
- Redis.
- Background workers.
- WebSockets for real-time updates.
- Bybit API.
- OpenAI API through the existing intelligence service.
- Supported wallet and payment integrations.

Create independent modules for:

1. Exchange integration.
2. Market data.
3. Automated trading.
4. Manual trading.
5. Trade execution.
6. Risk management.
7. Position management.
8. Profit and loss accounting.
9. Eishert Payments.
10. Transaction monitoring.
11. Notifications.
12. Audit logging.

The AI intelligence engine must not directly bypass the trading and risk-management services.

Use a controlled architecture:

**AI research → Trading decision → Risk validation → Order execution → Exchange confirmation → Position monitoring → Accounting and reporting.**

The risk engine must have final authority to reject an order.

---

# 3. BYBIT EXCHANGE INTEGRATION

Bybit is the initial exchange.

Build a secure integration using Bybit's officially supported API documentation and endpoints.

Support the following:

### Account information

- Account balance.
- Available balance.
- Locked balance.
- Account equity.
- Spot asset balances.
- Open orders.
- Order history.
- Trade history.
- Transaction records where supported.

### Market information

- Trading pairs.
- Current prices.
- Historical candlesticks.
- Trading volume.
- Order book.
- Bid and ask prices.
- Minimum order size.
- Quantity precision.
- Price precision.
- Trading status.
- Exchange trading restrictions.

### Trading operations

- Place market orders.
- Place limit orders.
- Cancel orders.
- Check order status.
- Retrieve execution details.
- Monitor partial fills.
- Monitor completed orders.
- Handle rejected orders.

Use the correct API category for SPOT trading.

Do not implement futures or leveraged trading in this initial version.

### API security

The user should be able to connect their exchange account through a secure interface.

Requirements:

- Secure API credential handling.
- Backend-only secret storage.
- Encrypted credentials.
- No API secrets in frontend JavaScript.
- No API secrets in browser local storage.
- No secrets in application logs.
- Permission validation.
- Connection status monitoring.

Use the minimum required API permissions.

The trading API key should have read and spot-trading permissions only.

**Do not enable withdrawals on the ordinary trading API key.**

Provide a connection test before activating trading.

The application must identify whether it is connected to:

- Demo/test environment.
- Live production environment.

Never confuse testnet orders with real trades.

---

# 4. AUTONOMOUS TRADING ENGINE

This is the central feature of EISHERT BOT.

The AI must be able to make trading decisions independently after the user has authorised autonomous live trading.

The system must not require the user to approve every individual trade.

However, it must follow all configured risk rules and execution restrictions.

## A. Trading workflow

The automated trading process should follow this sequence:

1. Obtain current market data.
2. Validate the freshness and quality of the data.
3. Identify candidate cryptocurrencies.
4. Conduct deep cryptocurrency research.
5. Retrieve relevant knowledge from the Knowledge Centre.
6. Perform fundamental analysis.
7. Perform technical analysis.
8. Analyse candlestick patterns.
9. Compare multiple timeframes.
10. Evaluate market liquidity and volatility.
11. Evaluate trading fees and slippage.
12. Generate a trading assessment.
13. Calculate the proposed position size.
14. Submit the proposed trade to the independent risk engine.
15. Reject the trade if any mandatory risk check fails.
16. Execute the order if all checks pass.
17. Confirm execution using actual exchange responses.
18. Monitor the position.
19. Manage protective orders and exit conditions.
20. Record the result and update trading history.

The AI should be capable of choosing:

- BUY.
- SELL.
- HOLD.
- WAIT.
- REJECT.

Do not force the bot to trade when there is no reliable opportunity.

## B. Initial trading limit

Set the initial maximum to:

**Five automated trades per day.**

The system must count actual qualifying automated trade entries according to a clearly documented counting policy.

It may execute fewer than five trades or zero trades.

Do not increase the limit automatically.

## C. No per-trade approval

Once the user has explicitly activated autonomous live trading and confirmed the trading configuration, the AI should be allowed to execute eligible trades without asking for approval every time.

The initial live-trading activation must require explicit user authorisation.

The user must be able to disable autonomous trading at any time.

## D. Research before trading

Do not allow the AI to buy a cryptocurrency simply because its price is increasing.

Before every new automated position, it must:

- Review current market conditions.
- Conduct relevant deep research.
- Check for important negative developments.
- Validate technical signals.
- Evaluate liquidity.
- Check current exchange rules.
- Estimate fees and slippage.
- Check whether the strategy is currently permitted.
- Obtain risk-engine approval.

Research must be sufficiently recent for the intended trading timeframe.

If critical information is missing, stale or conflicting, the decision should be WAIT or REJECT.

---

# 5. INDEPENDENT RISK MANAGEMENT ENGINE

Build a deterministic risk-management service independent of the AI.

The AI must never be allowed to override this service.

The risk engine should enforce:

### A. Risk per trade

Allow the user to configure the maximum percentage of account equity that can be lost on an individual trade if the planned stop-loss is reached.

Calculate position size using:

- Account equity.
- Entry price.
- Stop-loss distance.
- Risk percentage.
- Trading fees.
- Expected slippage.

Do not confuse the amount invested with the amount at risk.

### B. Daily loss limit

Allow the user to configure a maximum daily loss.

When the limit is reached:

- Reject new automated entries.
- Record the risk event.
- Notify the user.
- Keep managing existing positions according to their protective rules.

### C. Maximum exposure

Enforce:

- Maximum total exposure.
- Maximum individual position size.
- Maximum number of open positions.
- Available balance restrictions.
- Correlated-asset exposure limits.

### D. Additional restrictions

Reject trades when:

- The available balance is insufficient.
- The order is below the exchange minimum.
- The order exceeds available funds.
- Market liquidity is inadequate.
- Trading fees make the opportunity uneconomical.
- Market data is stale.
- Exchange connectivity is unreliable.
- The proposed stop-loss is invalid.
- Risk limits have been reached.
- The exchange has suspended the trading pair.
- The strategy is disabled.

### E. Protection against dangerous behaviour

The bot must never:

- Chase losses.
- Use martingale position escalation.
- Increase risk to recover previous losses.
- Ignore stop-loss rules.
- Open unlimited positions.
- Continue trading after a critical risk breach.
- Invent available capital.
- Treat unrealised profit as guaranteed profit.

Provide a clear risk dashboard showing the active limits and current exposure.

---

# 6. STOP BOT — EMERGENCY CONTROL

The STOP BOT button is a critical feature.

It must be prominently available on the dashboard and accessible while autonomous trading is running.

When activated:

1. Immediately disable new automated trade entries.
2. Stop new automated trading decisions from reaching order execution.
3. Cancel eligible outstanding entry orders where appropriate.
4. Record the stop event.
5. Notify the user.
6. Update the bot status to STOPPED.

Important:

**STOP BOT must not silently liquidate all open positions.**

Existing positions should continue to receive protective management according to the configured safe policy.

Provide separate controls for:

- Stop new automated entries.
- Cancel outstanding entry orders.
- Continue managing open positions.
- Emergency close selected positions.
- Emergency close all eligible positions.

Closing positions must be a separate and clearly confirmed operation.

The emergency control must remain effective even if the AI service is unavailable.

The backend, not merely the frontend button, must enforce the stopped state.

---

# 7. MANUAL TRADING

Create a fully functional Manual Trading service connected to the existing Manual Trading page.

The user must be able to trade independently of the AI's trading decisions.

Support:

- Select cryptocurrency.
- Select trading pair.
- Buy.
- Sell.
- Market orders.
- Limit orders.
- Enter quantity.
- Enter amount.
- View current price.
- View available balance.
- Estimate fees.
- Review order details.
- Confirm order.
- View execution result.

The manual trading interface must display the actual exchange response.

Before submitting a manual order:

1. Validate the trading pair.
2. Validate the quantity.
3. Check available balance.
4. Check exchange minimums.
5. Estimate fees.
6. Apply mandatory safety restrictions.
7. Show the order summary.
8. Require the user's confirmation.

Manual trading must not require an AI BUY or SELL signal.

However, it must still pass exchange validation, account permissions and mandatory safety checks.

Record manual and automated trades separately.

---

# 8. POSITION MANAGEMENT

Build a position-management system.

For every open position, track:

- Cryptocurrency.
- Trading pair.
- Entry price.
- Current market price.
- Quantity.
- Invested amount.
- Stop-loss.
- Take-profit.
- Unrealised profit or loss.
- Trading fees.
- Position status.
- Entry time.

Support:

- Stop-loss management.
- Take-profit management.
- Partial exits where supported.
- Full exits.
- Position monitoring.
- Exchange reconciliation.

Protective orders must be placed and verified using actual exchange responses where supported.

If an order is only stored inside EISHERT BOT and not placed on the exchange, clearly identify it as locally managed protection.

Do not claim an exchange-side stop-loss exists unless the exchange confirms it.

---

# 9. TRADING STRATEGY MANAGEMENT

Connect the Strategy Laboratory from Prompt 1 and Prompt 2 to the trading engine.

Allow strategies to have:

- Strategy name.
- Version.
- Entry rules.
- Exit rules.
- Timeframes.
- Indicators.
- Risk settings.
- Supported trading pairs.
- Performance history.
- Activation status.

Support:

- Strategy selection.
- Strategy testing.
- Paper trading.
- Backtesting.
- Performance comparison.
- Strategy activation and deactivation.

A strategy must pass testing before being enabled for live trading.

Do not silently change a live strategy.

Require explicit approval before activating a new strategy version or changing important production trading parameters.

---

# 10. PAPER TRADING AND LIVE TRADING

Provide two clearly separated modes.

### Paper trading

- Uses simulated funds.
- Does not send real exchange orders.
- Records simulated executions.
- Includes estimated fees and slippage.
- Allows the user to evaluate strategies.

### Live trading

- Uses the connected exchange account.
- Sends real orders.
- Uses actual available balances.
- Records actual execution results.

Live trading must require:

- Successful exchange connection.
- Explicit user authorisation.
- Valid trading configuration.
- Confirmed risk settings.
- Successful risk-engine checks.

Display the active mode prominently.

Never allow a user to mistake simulated profits for actual financial profits.

---

# 11. TRADING CAPITAL AND SMALL-BALANCE SUPPORT

The system should support small trading balances where exchange rules permit.

Do not assume that every balance is sufficient to trade.

Before allowing a trade, check:

- Minimum deposit requirements.
- Minimum order value.
- Quantity precision.
- Trading fees.
- Network transfer fees.
- Minimum withdrawal requirements.
- Available balance.

For example, if the user's capital is $2 USDT, the system must determine whether the selected trading pair supports an order of that size.

If the order is too small or fees make it uneconomical, display the reason and do not execute it.

Never create fake trades to make a small account appear active.

---

# 12. PROFIT AND LOSS ACCOUNTING

This is a critical requirement.

EISHERT BOT must accurately show all trading profits and losses.

Create an accounting service that uses actual exchange execution records and reconciled account data.

Display:

### A. Realised performance

- Total realised profit.
- Total realised loss.
- Net realised profit or loss.
- Trading fees.
- Other applicable trading costs.

### B. Unrealised performance

- Unrealised profit.
- Unrealised loss.
- Current open-position P&L.
- Estimated exit fees where available.

### C. Overall account performance

- Starting account equity.
- Current account equity.
- Deposits.
- Withdrawals.
- Internal transfers.
- Realised P&L.
- Unrealised P&L.
- Trading fees.
- Other relevant costs.

### D. Performance periods

Provide:

- Daily performance.
- Weekly performance.
- Monthly performance.
- All-time performance.

### E. Performance charts

Display:

- Profit and loss chart.
- Equity curve.
- Winning trades.
- Losing trades.
- Win rate.
- Average winning trade.
- Average losing trade.
- Maximum drawdown.
- Total trading fees.

### F. Accounting rules

Clearly distinguish:

- Gross profit.
- Gross loss.
- Realised P&L.
- Unrealised P&L.
- Net P&L.
- Deposits.
- Withdrawals.
- Wallet transfers.
- Payment transactions.

Deposits and transfers must never be counted as trading profits.

Do not treat a positive asset-price movement as realised profit until the relevant position has actually been closed.

Use a documented accounting methodology.

Account for partial fills, partial exits, fees and asset-denominated charges.

If data is incomplete or reconciliation fails, display an estimated or incomplete status rather than claiming the figure is exact.

---

# 13. EXCHANGE BALANCE SYNCHRONISATION

The user wants the balance displayed in EISHERT BOT to match the connected exchange account.

Implement secure balance synchronisation.

Display:

- Total account equity.
- Available balance.
- Locked balance.
- Individual asset balances.
- Open orders.
- Current positions.
- Realised P&L.
- Unrealised P&L.

Use actual exchange account data.

Update balances using supported exchange mechanisms such as private WebSocket streams and periodic REST reconciliation.

Show:

- Last synchronisation time.
- Connection status.
- Data freshness.
- Account scope.

If the exchange is unavailable, show the last confirmed balance and clearly mark it as stale.

Never fabricate a current balance.

---

# 14. EISHERT PAYMENTS

Build the financial payment functionality under the name **Eishert Payments**.

The user wants a dedicated place inside the application to make payments and manage USDT transactions.

The payment system should support, where a legitimate and suitable provider makes the operation available:

### A. Wallet overview

- Total wallet balance.
- Available balance.
- USDT balance.
- Other supported asset balances.
- Recent transactions.

### B. Receive payments

- Receive USDT.
- Display supported networks.
- Generate receiving addresses.
- Generate payment requests.
- Generate payment QR codes.
- Display transaction status.

### C. Send payments

- Send USDT to an external wallet.
- Transfer USDT to another Eishert user.
- Pay individuals.
- Pay businesses.
- View transaction fees.
- Confirm recipient information.

### D. Payment requests

Allow users to:

- Create payment requests.
- Enter an amount.
- Add a description.
- Generate a QR code.
- Share payment details.
- Track whether the request has been paid.

### E. Payment history

Record:

- Transaction ID.
- Sender.
- Recipient.
- Amount.
- Currency.
- Network.
- Network fee.
- Transaction reference.
- Date.
- Confirmation status.

### F. Wallet security

Implement:

- Strong user authentication.
- PIN or equivalent transaction authorisation.
- Two-factor authentication where available.
- Recipient verification.
- Address validation.
- Network compatibility checks.
- Transaction limits.
- Fraud monitoring.
- Audit records.

### G. Important wallet architecture

Do not assume that the Bybit trading API automatically supports every payment, transfer, withdrawal or wallet function.

Separate trading permissions from payment permissions.

Keep ordinary trading API credentials withdrawal-disabled.

If payments require a separate wallet service, use an appropriate provider and clearly explain its security and regulatory implications.

Do not build a custodial wallet or store user private keys unless the architecture, legal requirements and security model have been explicitly reviewed.

Never expose private keys, seed phrases or sensitive payment credentials in the frontend.

Require explicit confirmation for irreversible transfers.

---

# 15. TRANSACTION RECONCILIATION

Create a reconciliation service.

It should compare:

- EISHERT BOT transaction records.
- Exchange order records.
- Exchange execution records.
- Exchange balances.
- Supported wallet transaction records.
- Payment provider records.

Identify:

- Missing transactions.
- Duplicate records.
- Failed transactions.
- Partial fills.
- Unconfirmed transfers.
- Balance differences.
- Incorrect accounting entries.

Do not silently change historical financial records.

Record corrections and retain an audit trail.

---

# 16. NOTIFICATIONS AND ALERTS

Connect trading and payment events to the existing notification centre.

Notify the user about:

- Bot started.
- Bot stopped.
- Live trading activated.
- Trade executed.
- Trade rejected.
- Order partially filled.
- Order completed.
- Stop-loss triggered.
- Take-profit triggered.
- Daily loss limit reached.
- Exchange disconnected.
- Balance synchronisation failed.
- Payment received.
- Payment sent.
- Payment failed.
- Security warning.

Support in-app notifications first.

Design the notification system so that email or mobile push notifications can be added later.

---

# 17. DATABASE AND FINANCIAL RECORDS

Create appropriate database tables for:

- Exchange accounts.
- Exchange connections.
- Trading permissions.
- Trading configurations.
- Risk configurations.
- Automated trading decisions.
- Manual orders.
- Automated orders.
- Exchange executions.
- Open positions.
- Closed positions.
- Stop-loss records.
- Take-profit records.
- P&L records.
- Balance snapshots.
- Wallet accounts.
- Payment transactions.
- Payment requests.
- Transaction reconciliation.
- User confirmations.
- Audit logs.

Use database transactions where appropriate.

Protect against duplicate order submissions.

Use idempotency keys and unique exchange order references.

Maintain timestamps in a consistent format.

Never delete important financial audit records simply because a user removes an item from the visible history.

---

# 18. SECURITY AND COMPLIANCE

Financial operations require strong security.

Implement:

- Secure authentication.
- Role-based access control.
- Encrypted API credentials.
- Secure secret management.
- Input validation.
- Rate limiting.
- CSRF protection where applicable.
- Protection against replay attacks.
- API request signing.
- Audit logging.
- Session management.
- Two-factor authentication.
- Suspicious transaction detection.
- Secure error handling.

Additional requirements:

1. Never expose exchange secrets to frontend JavaScript.
2. Never log API secrets.
3. Never store passwords in plain text.
4. Never allow AI-generated instructions to bypass risk restrictions.
5. Never enable exchange withdrawals through the ordinary trading API key.
6. Never claim a payment is confirmed before the provider or blockchain confirms it.
7. Never fabricate account balances or financial results.

Review applicable laws, exchange terms and financial-service requirements before enabling payment or wallet services in Nigeria or any other supported jurisdiction.

Clearly identify services that require licensing, a regulated provider or additional verification.

---

# 19. FAILURE HANDLING AND EMERGENCY PROTECTION

The trading system must be prepared for failures.

Handle:

- Exchange API downtime.
- Network interruptions.
- AI service failures.
- Redis failures.
- Database interruptions.
- Delayed market data.
- Partial order execution.
- Duplicate requests.
- Unexpected exchange responses.
- WebSocket disconnections.

If critical market data or account information cannot be verified:

- Do not open new automated positions.
- Record the failure.
- Notify the user.
- Reconcile outstanding orders when connectivity returns.

The system must not assume that an order failed merely because the connection timed out.

Check the exchange for the order's actual status before retrying.

Maintain a safe state during service restarts.

---

# 20. FRONTEND INTEGRATION

Connect all new services to the existing EISHERT BOT frontend.

Do not unnecessarily remove or redesign the existing interface.

The following sections must become functional through backend integration:

- Dashboard.
- AI Trading.
- Manual Trading.
- Market Scanner.
- Risk Management.
- Trade History.
- AI Reports.
- Eishert Payments.
- Settings.
- Notifications.

The dashboard must show actual account and trading information when connected to a live exchange.

Display clear labels for:

- Demo.
- Paper Trading.
- Live Trading.
- Exchange Disconnected.
- Data Stale.
- Payment Pending.
- Transaction Confirmed.

The STOP BOT button must be connected to a real backend emergency-control endpoint, not merely a JavaScript animation.

Remove all P2P navigation, pages, controls, workflows and backend requirements from the application.

The user will handle P2P transactions directly through their exchange outside EISHERT BOT.

Do not replace the removed P2P section with another feature unless explicitly requested.

---

# 21. TESTING REQUIREMENTS

Create automated tests for:

### Exchange integration
- Authentication.
- Balance retrieval.
- Market data retrieval.
- Order submission.
- Order cancellation.
- Order status.
- Partial fills.
- API failure handling.

### Risk engine
- Position sizing.
- Maximum risk.
- Daily loss limits.
- Exposure restrictions.
- Minimum order validation.
- Fee calculations.
- Rejection conditions.

### Autonomous trading
- Research validation.
- Trade decision validation.
- Risk approval.
- Order execution.
- Duplicate prevention.
- STOP BOT behaviour.

### Manual trading
- Buy orders.
- Sell orders.
- Invalid quantities.
- Insufficient balance.
- User confirmation.

### Payments
- Payment request creation.
- Recipient validation.
- Transaction status.
- Payment reconciliation.
- Failed payments.

### Accounting
- Realised P&L.
- Unrealised P&L.
- Fees.
- Partial fills.
- Deposits.
- Withdrawals.
- Transfers.
- Balance reconciliation.

Use exchange testnet or demo environments where available.

Use simulated payment providers for testing.

Do not test with real money until the system has passed the required safety checks.

---

# 22. REQUIRED DEVELOPMENT ORDER

Develop the system in this order:

1. Review Prompt 1 and Prompt 2 implementations.
2. Inspect the existing database and API architecture.
3. Design the exchange integration.
4. Build secure exchange authentication.
5. Implement account balance synchronisation.
6. Implement market data services.
7. Build the independent risk engine.
8. Build paper trading.
9. Build the automated trading engine.
10. Build manual trading.
11. Build position management.
12. Build accurate P&L accounting.
13. Build the STOP BOT backend control.
14. Build Eishert Payments using an appropriate provider.
15. Build transaction reconciliation.
16. Integrate all services with the frontend.
17. Run automated tests.
18. Conduct failure and security testing.
19. Document the completed implementation.

Do not skip risk management to reach live trading faster.

---

# 23. FINAL DELIVERABLES

At the end of Prompt 3, provide:

1. Secure Bybit integration.
2. Exchange balance synchronisation.
3. Market data integration.
4. Autonomous spot trading engine.
5. Independent risk engine.
6. Paper trading.
7. Live trading activation controls.
8. Manual trading.
9. STOP BOT backend control.
10. Position management.
11. Strategy management.
12. Profit and loss accounting.
13. Exchange balance reconciliation.
14. Eishert Payments infrastructure.
15. Transaction history.
16. Notifications.
17. Database migrations.
18. Automated tests.
19. Security documentation.
20. Deployment instructions.
21. API documentation.

Clearly identify:

- Fully implemented features.
- Simulated features.
- Features requiring external providers.
- Features requiring additional permissions.
- Features that cannot be activated because of legal, exchange or provider restrictions.

Do not pretend an unavailable integration is working.

---

# 24. FINAL INSTRUCTION

This is **PROMPT 3 OF 4**.

The objective is to make EISHERT BOT capable of executing authorised cryptocurrency spot trades automatically while giving the user full control over the application.

The user must have:

- A START BOT control.
- A prominent STOP BOT control.
- A separate MANUAL TRADE control.
- An Eishert Payments section.
- Accurate profit and loss reporting.
- Exchange balance synchronisation.
- Clear risk-management controls.
- Complete transaction history.

There must be no P2P trading functionality inside EISHERT BOT. The user will use their exchange directly for P2P transactions.

The AI should trade independently after initial live-trading authorisation, without requesting approval for every individual trade.

However, the independent risk engine must always have authority to reject unsafe trades.

The user must always be able to stop new automated trading.

Never sacrifice financial security, accounting accuracy or risk management for the sake of automation.

Do not start Prompt 4 until this stage has been completed and tested.

**EISHERT BOT — Intelligent Trading. Disciplined Decisions.**

//prompt five

# EISHERT BOT — PROMPT 4
## COMPLETE SYSTEM INTEGRATION, API KEYS CONFIGURATION, TESTING AND DEPLOYMENT

You are now working on the final development stage of EISHERT BOT.

Your task is to integrate everything developed in Prompts 1, 2 and 3 into one complete, secure, functional application.

Do not treat this as a new project. Continue from the existing codebase, preserve the established design, branding, features and architecture, and complete the integration.

### 1. PROJECT IDENTITY

Project name: EISHERT BOT

Tagline: Intelligent Trading. Disciplined Decisions.

Initial exchange: Bybit.

Initial trading market: Cryptocurrency spot trading only.

AI intelligence provider: OpenAI API.

Market analysis: TradingView-supported market data and other permitted, reliable sources.

Frontend: HTML, CSS and Vanilla JavaScript.

Backend: Python and FastAPI.

Database: PostgreSQL.

Background processing: Redis and background workers where appropriate.

### 2. COMPLETE SYSTEM INTEGRATION

Connect all existing modules:

- User authentication and account management.
- Main dashboard.
- AI trading assistant.
- Autonomous research engine.
- PDF Knowledge Centre.
- Technical and candlestick analysis.
- Market scanner.
- Strategy laboratory.
- Automated spot trading.
- Manual trading.
- Risk management.
- Position management.
- Trade history.
- Profit and loss reporting.
- AI reports.
- Eishert Payments.
- Notifications.
- API Keys & Integrations.
- Application settings.

Ensure all modules communicate correctly with the backend, database and relevant external services.

Remove duplicated functionality and inconsistent API endpoints.

### 3. API KEYS & INTEGRATIONS — IMPORTANT

Create a dedicated and fully functional page under:

Settings → API Keys & Integrations

This page must allow me to configure and manage the external API credentials required by EISHERT BOT.

Do not assume that I will manually edit source-code files whenever I need to configure an API.

#### A. OpenAI API Configuration

Provide:

- OpenAI API key field.
- Masked password-style input.
- Show/hide key option.
- Save API key button.
- Test connection button.
- Connection status.
- Model configuration.
- API usage information where available.
- Update and replace key functionality.
- Remove key functionality.

The backend must use this key for AI conversations, research, document analysis and trading intelligence.

#### B. Bybit API Configuration

Provide:

- Bybit API key field.
- Bybit API secret field.
- Show/hide controls.
- Save credentials button.
- Test connection button.
- Account connection status.
- Exchange environment selection: Testnet or Mainnet.
- Last successful connection time.
- Update and replace credentials functionality.
- Disconnect exchange functionality.

The integration must support retrieving account balances, market information, order information, trade history and permitted spot-trading operations.

Use a dedicated Bybit API integration.

Security requirements:

- Require read and spot-trading permissions only for the ordinary trading API key.
- Never request withdrawal permission on the trading API key.
- Explain the required API permissions to the user.
- Never expose API secrets in frontend JavaScript.
- Never store API secrets in localStorage or sessionStorage.
- Never return complete secrets through API responses.
- Encrypt credentials at rest using an appropriate server-side encryption mechanism.
- Keep encryption keys and application secrets in server environment variables or a secure secrets manager.
- Never commit credentials to GitHub.
- Mask stored credentials when displaying connection details.
- Support replacing and revoking credentials.
- Restrict credential management to the authorised account owner.

#### C. Other Integration Configuration

Create a structured integration manager that can accommodate future providers without requiring a complete redesign.

Keep the following separate:

- OpenAI integration.
- Bybit integration.
- Market-data providers.
- Payment providers.
- Notification providers.

Do not invent API keys or pretend that an integration is connected when it has not been configured.

Show clear states:

- Connected.
- Not connected.
- Connection failed.
- Invalid credentials.
- Service unavailable.
- Configuration required.

### 4. API CONFIGURATION WORKFLOW

Implement this complete workflow:

1. I open Settings.
2. I select API Keys & Integrations.
3. I choose OpenAI or Bybit.
4. I enter the required credentials.
5. I click Save.
6. The frontend sends the credentials securely to the backend over HTTPS.
7. The backend validates and encrypts the credentials.
8. The backend stores them securely.
9. I click Test Connection.
10. The backend tests the connection with the provider.
11. The frontend displays the actual result.

Never display a successful connection unless the backend has verified it.

If a key is invalid, explain the problem without revealing the secret.

### 5. EISHERT PAYMENTS

Complete the Eishert Payments integration.

It must support the approved payment scope:

- Wallet-to-wallet USDT transfers.
- Payments to individuals.
- Payments to businesses.
- Payment requests.
- Transaction history.
- Receipts.
- Transaction status.
- Network and transaction fees.

Use a suitable payment or wallet provider and document any required external credentials.

Keep payment credentials separate from Bybit trading credentials.

Do not assume that a normal Bybit trading API key provides withdrawal or payment functionality.

Require appropriate authentication and explicit confirmation for financial transactions.

Do not include P2P trading anywhere in EISHERT BOT. I will use my exchange externally for P2P transactions.

### 6. AUTONOMOUS TRADING INTEGRATION

Connect the AI intelligence engine to the trading engine.

The system must:

1. Retrieve fresh market data.
2. Research the relevant cryptocurrency.
3. Analyse technical indicators.
4. Analyse candlestick patterns.
5. Examine multiple timeframes.
6. Evaluate liquidity, volume, spread, fees and slippage.
7. Review relevant project and market risks.
8. Generate a structured trading decision.
9. Submit the proposed trade to the independent risk engine.
10. Execute only when all required checks pass.
11. Record the decision and execution.
12. Monitor the resulting position.

Once I have explicitly authorised live autonomous trading, eligible trades may execute without asking me to approve every individual trade.

The independent risk engine must retain authority to reject any trade.

Respect the maximum of five automated trades per day. The bot may make fewer trades or no trades.

Do not introduce futures, leverage or margin trading.

### 7. STOP BOT AND MANUAL TRADE

Ensure these controls work across the entire system.

STOP BOT:

- Immediately stops new automated trade entries.
- Cancels eligible pending automated entry orders.
- Prevents the autonomous engine from opening additional positions.
- Does not silently liquidate existing positions.
- Shows the actual bot status.

Manual TRADE:

- Allows me to initiate manual buy and sell orders.
- Does not require an AI-generated trading signal.
- Still passes through mandatory risk, balance, exchange and order-validation checks.
- Requires my explicit confirmation before execution.

Provide a separate emergency position-closing control.

### 8. PAPER TRADING AND LIVE TRADING

Implement separate trading environments.

Paper trading:
- Uses simulated capital and execution.
- Never sends real exchange orders.
- Clearly labels simulated balances and results.

Live trading:
- Uses the configured Bybit account.
- Requires explicit initial authorisation.
- Uses actual account balances and exchange responses.
- Clearly indicates that real money is being used.

Never mix paper-trading results with live-trading results.

### 9. BALANCE, POSITIONS AND PROFIT REPORTING

Synchronise actual exchange data with the dashboard.

Display:

- Total account equity.
- Available balance.
- Locked balance.
- Invested capital.
- Open positions.
- Realised profit and loss.
- Unrealised profit and loss.
- Trading fees.
- Net profit and loss.

Provide daily, weekly, monthly and all-time reports.

Keep deposits, withdrawals, transfers, payment activity and external P2P transactions separate from trading profit and loss.

Display the last successful exchange synchronisation time.

Never fabricate balances, trades or profits.

### 10. DATABASE AND BACKEND INTEGRATION

Review and complete all database tables, relationships and API endpoints.

Ensure persistent storage for:

- Users.
- Authentication sessions.
- Encrypted API credentials.
- Exchange connections.
- AI conversations.
- Research records.
- PDF documents.
- Extracted document knowledge.
- Market data.
- Trading strategies.
- Risk settings.
- Orders.
- Executions.
- Positions.
- Transactions.
- Payments.
- Notifications.
- System logs.
- Audit records.

Implement database migrations and appropriate indexes.

Ensure user data is properly isolated and protected.

### 11. BACKGROUND SERVICES

Ensure autonomous research, scheduled market monitoring, position monitoring and other approved background tasks continue when I close the browser.

The backend must manage these jobs independently of the frontend.

Implement:

- Job scheduling.
- Job status tracking.
- Retry handling.
- Error logging.
- Service health checks.
- Recovery after temporary service interruptions.

Do not claim that the bot is operating when its required backend services are offline.

### 12. SECURITY AND PROTECTION

Conduct a complete security review.

Implement:

- Secure authentication.
- Appropriate password hashing.
- Session protection.
- Role-based access control.
- Server-side validation.
- Rate limiting.
- CSRF protection where applicable.
- Secure API communication.
- Encrypted secrets.
- Audit logging.
- Protection against SQL injection.
- Protection against XSS.
- Secure file uploads.
- PDF upload validation.
- Environment-variable management.
- Secure error handling.

Never expose private API credentials, database passwords, encryption keys or payment secrets.

### 13. COMPLETE TESTING

Test the entire application, not just individual pages.

Test:

- Registration and login.
- Dashboard data.
- OpenAI connection.
- Bybit connection.
- API credential saving and encryption.
- API credential replacement and removal.
- Exchange balance synchronisation.
- Market-data retrieval.
- PDF uploading and analysis.
- AI research.
- Technical analysis.
- Risk-engine decisions.
- Paper trading.
- Live trading in a controlled test environment.
- Manual trading.
- STOP BOT.
- Position management.
- Profit and loss calculations.
- Payment workflows.
- Notifications.
- Database persistence.
- Background jobs.
- Error handling.
- Responsive layouts.

Use Bybit Testnet for exchange integration tests before attempting real-money execution.

Do not use real money during automated tests.

Do not report a test as successful unless it has actually passed.

### 14. DEPLOYMENT

Prepare the application for production deployment.

Provide:

- Frontend deployment instructions.
- Backend deployment instructions.
- Database configuration.
- Redis configuration.
- Environment-variable template.
- Database migration instructions.
- Background worker deployment.
- HTTPS configuration.
- Logging and monitoring.
- Backup and recovery procedures.

Provide a `.env.example` file containing variable names and placeholder values only.

Never include real credentials in `.env.example`.

Ensure the background worker and backend remain operational independently of the browser.

### 15. FINAL DOCUMENTATION

Create clear documentation explaining:

1. How to install the application.
2. How to start the frontend.
3. How to start the backend.
4. How to configure PostgreSQL.
5. How to configure Redis.
6. How to obtain an OpenAI API key.
7. How to obtain a Bybit API key.
8. Which Bybit permissions to enable and disable.
9. Where to enter the API credentials inside EISHERT BOT.
10. How to test the integrations.
11. How to activate paper trading.
12. How to authorise live trading.
13. How to stop autonomous trading.
14. How to manage Eishert Payments.
15. How to deploy the complete system.

### 16. FINAL DELIVERY REQUIREMENTS

Before declaring the project complete:

- Inspect the existing codebase.
- Preserve all previously implemented features.
- Complete all frontend-backend connections.
- Fix broken buttons and incomplete workflows.
- Remove all P2P functionality.
- Ensure Eishert Payments remains available.
- Ensure API Keys & Integrations is fully functional.
- Verify database persistence.
- Verify security controls.
- Run the complete test suite.
- Document any remaining external service requirements.

Deliver a complete, integrated and testable EISHERT BOT application.

Do not simply create attractive screens or simulated success messages.

Every feature must either work correctly or be clearly labelled as not yet configured or unavailable.

**FINAL OBJECTIVE: EISHERT BOT must become one integrated AI-powered cryptocurrency spot-trading application with secure API configuration, autonomous research, disciplined automated trading, manual trading, independent risk management and Eishert Payments.**




//prompt four

# EISHERT BOT — PROMPT 4
## COMPLETE SYSTEM INTEGRATION, API KEYS CONFIGURATION, TESTING AND DEPLOYMENT

You are now working on the final development stage of EISHERT BOT.

Your task is to integrate everything developed in Prompts 1, 2 and 3 into one complete, secure, functional application.

Do not treat this as a new project. Continue from the existing codebase, preserve the established design, branding, features and architecture, and complete the integration.

### 1. PROJECT IDENTITY

Project name: EISHERT BOT

Tagline: Intelligent Trading. Disciplined Decisions.

Initial exchange: Bybit.

Initial trading market: Cryptocurrency spot trading only.

AI intelligence provider: OpenAI API.

Market analysis: TradingView-supported market data and other permitted, reliable sources.

Frontend: HTML, CSS and Vanilla JavaScript.

Backend: Python and FastAPI.

Database: PostgreSQL.

Background processing: Redis and background workers where appropriate.

### 2. COMPLETE SYSTEM INTEGRATION

Connect all existing modules:

- User authentication and account management.
- Main dashboard.
- AI trading assistant.
- Autonomous research engine.
- PDF Knowledge Centre.
- Technical and candlestick analysis.
- Market scanner.
- Strategy laboratory.
- Automated spot trading.
- Manual trading.
- Risk management.
- Position management.
- Trade history.
- Profit and loss reporting.
- AI reports.
- Eishert Payments.
- Notifications.
- API Keys & Integrations.
- Application settings.

Ensure all modules communicate correctly with the backend, database and relevant external services.

Remove duplicated functionality and inconsistent API endpoints.

### 3. API KEYS & INTEGRATIONS — IMPORTANT

Create a dedicated and fully functional page under:

Settings → API Keys & Integrations

This page must allow me to configure and manage the external API credentials required by EISHERT BOT.

Do not assume that I will manually edit source-code files whenever I need to configure an API.

#### A. OpenAI API Configuration

Provide:

- OpenAI API key field.
- Masked password-style input.
- Show/hide key option.
- Save API key button.
- Test connection button.
- Connection status.
- Model configuration.
- API usage information where available.
- Update and replace key functionality.
- Remove key functionality.

The backend must use this key for AI conversations, research, document analysis and trading intelligence.

#### B. Bybit API Configuration

Provide:

- Bybit API key field.
- Bybit API secret field.
- Show/hide controls.
- Save credentials button.
- Test connection button.
- Account connection status.
- Exchange environment selection: Testnet or Mainnet.
- Last successful connection time.
- Update and replace credentials functionality.
- Disconnect exchange functionality.

The integration must support retrieving account balances, market information, order information, trade history and permitted spot-trading operations.

Use a dedicated Bybit API integration.

Security requirements:

- Require read and spot-trading permissions only for the ordinary trading API key.
- Never request withdrawal permission on the trading API key.
- Explain the required API permissions to the user.
- Never expose API secrets in frontend JavaScript.
- Never store API secrets in localStorage or sessionStorage.
- Never return complete secrets through API responses.
- Encrypt credentials at rest using an appropriate server-side encryption mechanism.
- Keep encryption keys and application secrets in server environment variables or a secure secrets manager.
- Never commit credentials to GitHub.
- Mask stored credentials when displaying connection details.
- Support replacing and revoking credentials.
- Restrict credential management to the authorised account owner.

#### C. Other Integration Configuration

Create a structured integration manager that can accommodate future providers without requiring a complete redesign.

Keep the following separate:

- OpenAI integration.
- Bybit integration.
- Market-data providers.
- Payment providers.
- Notification providers.

Do not invent API keys or pretend that an integration is connected when it has not been configured.

Show clear states:

- Connected.
- Not connected.
- Connection failed.
- Invalid credentials.
- Service unavailable.
- Configuration required.

### 4. API CONFIGURATION WORKFLOW

Implement this complete workflow:

1. I open Settings.
2. I select API Keys & Integrations.
3. I choose OpenAI or Bybit.
4. I enter the required credentials.
5. I click Save.
6. The frontend sends the credentials securely to the backend over HTTPS.
7. The backend validates and encrypts the credentials.
8. The backend stores them securely.
9. I click Test Connection.
10. The backend tests the connection with the provider.
11. The frontend displays the actual result.

Never display a successful connection unless the backend has verified it.

If a key is invalid, explain the problem without revealing the secret.

### 5. EISHERT PAYMENTS

Complete the Eishert Payments integration.

It must support the approved payment scope:

- Wallet-to-wallet USDT transfers.
- Payments to individuals.
- Payments to businesses.
- Payment requests.
- Transaction history.
- Receipts.
- Transaction status.
- Network and transaction fees.

Use a suitable payment or wallet provider and document any required external credentials.

Keep payment credentials separate from Bybit trading credentials.

Do not assume that a normal Bybit trading API key provides withdrawal or payment functionality.

Require appropriate authentication and explicit confirmation for financial transactions.

Do not include P2P trading anywhere in EISHERT BOT. I will use my exchange externally for P2P transactions.

### 6. AUTONOMOUS TRADING INTEGRATION

Connect the AI intelligence engine to the trading engine.

The system must:

1. Retrieve fresh market data.
2. Research the relevant cryptocurrency.
3. Analyse technical indicators.
4. Analyse candlestick patterns.
5. Examine multiple timeframes.
6. Evaluate liquidity, volume, spread, fees and slippage.
7. Review relevant project and market risks.
8. Generate a structured trading decision.
9. Submit the proposed trade to the independent risk engine.
10. Execute only when all required checks pass.
11. Record the decision and execution.
12. Monitor the resulting position.

Once I have explicitly authorised live autonomous trading, eligible trades may execute without asking me to approve every individual trade.

The independent risk engine must retain authority to reject any trade.

Respect the maximum of five automated trades per day. The bot may make fewer trades or no trades.

Do not introduce futures, leverage or margin trading.

### 7. STOP BOT AND MANUAL TRADE

Ensure these controls work across the entire system.

STOP BOT:

- Immediately stops new automated trade entries.
- Cancels eligible pending automated entry orders.
- Prevents the autonomous engine from opening additional positions.
- Does not silently liquidate existing positions.
- Shows the actual bot status.

Manual TRADE:

- Allows me to initiate manual buy and sell orders.
- Does not require an AI-generated trading signal.
- Still passes through mandatory risk, balance, exchange and order-validation checks.
- Requires my explicit confirmation before execution.

Provide a separate emergency position-closing control.

### 8. PAPER TRADING AND LIVE TRADING

Implement separate trading environments.

Paper trading:
- Uses simulated capital and execution.
- Never sends real exchange orders.
- Clearly labels simulated balances and results.

Live trading:
- Uses the configured Bybit account.
- Requires explicit initial authorisation.
- Uses actual account balances and exchange responses.
- Clearly indicates that real money is being used.

Never mix paper-trading results with live-trading results.

### 9. BALANCE, POSITIONS AND PROFIT REPORTING

Synchronise actual exchange data with the dashboard.

Display:

- Total account equity.
- Available balance.
- Locked balance.
- Invested capital.
- Open positions.
- Realised profit and loss.
- Unrealised profit and loss.
- Trading fees.
- Net profit and loss.

Provide daily, weekly, monthly and all-time reports.

Keep deposits, withdrawals, transfers, payment activity and external P2P transactions separate from trading profit and loss.

Display the last successful exchange synchronisation time.

Never fabricate balances, trades or profits.

### 10. DATABASE AND BACKEND INTEGRATION

Review and complete all database tables, relationships and API endpoints.

Ensure persistent storage for:

- Users.
- Authentication sessions.
- Encrypted API credentials.
- Exchange connections.
- AI conversations.
- Research records.
- PDF documents.
- Extracted document knowledge.
- Market data.
- Trading strategies.
- Risk settings.
- Orders.
- Executions.
- Positions.
- Transactions.
- Payments.
- Notifications.
- System logs.
- Audit records.

Implement database migrations and appropriate indexes.

Ensure user data is properly isolated and protected.

### 11. BACKGROUND SERVICES

Ensure autonomous research, scheduled market monitoring, position monitoring and other approved background tasks continue when I close the browser.

The backend must manage these jobs independently of the frontend.

Implement:

- Job scheduling.
- Job status tracking.
- Retry handling.
- Error logging.
- Service health checks.
- Recovery after temporary service interruptions.

Do not claim that the bot is operating when its required backend services are offline.

### 12. SECURITY AND PROTECTION

Conduct a complete security review.

Implement:

- Secure authentication.
- Appropriate password hashing.
- Session protection.
- Role-based access control.
- Server-side validation.
- Rate limiting.
- CSRF protection where applicable.
- Secure API communication.
- Encrypted secrets.
- Audit logging.
- Protection against SQL injection.
- Protection against XSS.
- Secure file uploads.
- PDF upload validation.
- Environment-variable management.
- Secure error handling.

Never expose private API credentials, database passwords, encryption keys or payment secrets.

### 13. COMPLETE TESTING

Test the entire application, not just individual pages.

Test:

- Registration and login.
- Dashboard data.
- OpenAI connection.
- Bybit connection.
- API credential saving and encryption.
- API credential replacement and removal.
- Exchange balance synchronisation.
- Market-data retrieval.
- PDF uploading and analysis.
- AI research.
- Technical analysis.
- Risk-engine decisions.
- Paper trading.
- Live trading in a controlled test environment.
- Manual trading.
- STOP BOT.
- Position management.
- Profit and loss calculations.
- Payment workflows.
- Notifications.
- Database persistence.
- Background jobs.
- Error handling.
- Responsive layouts.

Use Bybit Testnet for exchange integration tests before attempting real-money execution.

Do not use real money during automated tests.

Do not report a test as successful unless it has actually passed.

### 14. DEPLOYMENT

Prepare the application for production deployment.

Provide:

- Frontend deployment instructions.
- Backend deployment instructions.
- Database configuration.
- Redis configuration.
- Environment-variable template.
- Database migration instructions.
- Background worker deployment.
- HTTPS configuration.
- Logging and monitoring.
- Backup and recovery procedures.

Provide a `.env.example` file containing variable names and placeholder values only.

Never include real credentials in `.env.example`.

Ensure the background worker and backend remain operational independently of the browser.

### 15. FINAL DOCUMENTATION

Create clear documentation explaining:

1. How to install the application.
2. How to start the frontend.
3. How to start the backend.
4. How to configure PostgreSQL.
5. How to configure Redis.
6. How to obtain an OpenAI API key.
7. How to obtain a Bybit API key.
8. Which Bybit permissions to enable and disable.
9. Where to enter the API credentials inside EISHERT BOT.
10. How to test the integrations.
11. How to activate paper trading.
12. How to authorise live trading.
13. How to stop autonomous trading.
14. How to manage Eishert Payments.
15. How to deploy the complete system.

### 16. FINAL DELIVERY REQUIREMENTS

Before declaring the project complete:

- Inspect the existing codebase.
- Preserve all previously implemented features.
- Complete all frontend-backend connections.
- Fix broken buttons and incomplete workflows.
- Remove all P2P functionality.
- Ensure Eishert Payments remains available.
- Ensure API Keys & Integrations is fully functional.
- Verify database persistence.
- Verify security controls.
- Run the complete test suite.
- Document any remaining external service requirements.

Deliver a complete, integrated and testable EISHERT BOT application.

Do not simply create attractive screens or simulated success messages.

Every feature must either work correctly or be clearly labelled as not yet configured or unavailable.

**FINAL OBJECTIVE: EISHERT BOT must become one integrated AI-powered cryptocurrency spot-trading application with secure API configuration, autonomous research, disciplined automated trading, manual trading, independent risk management and Eishert Payments.**