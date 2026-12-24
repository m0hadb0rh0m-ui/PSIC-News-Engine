# PSIC News Engine
Public-source news monitoring for Gaza and the West Bank. Human review before publication.
## Setup
Set repository Actions secrets TELEGRAM_BOT_TOKEN and TELEGRAM_REVIEW_CHAT_ID (a private review chat, not the public channel). Start the bot in that chat first.
Run the workflow manually. It fetches public humanitarian reports from ReliefWeb and sends a digest to the review chat. Forward verified items manually to the channel.
No public channel posting, live tactical tracking, or private data collection.
The initial source is ReliefWeb; coverage is not comprehensive. Scheduled runs are best effort.
