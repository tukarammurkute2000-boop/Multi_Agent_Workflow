from config.settings import (
    APIFY_API_TOKEN, SENDGRID_API_KEY,
    TWITTER_API_KEY, TWITTER_API_SECRET,
    TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_SECRET,
    LINKEDIN_CLIENT_ID, LINKEDIN_CLIENT_SECRET,
    GOOGLE_SERVICE_ACCOUNT_JSON,
)


async def scrape_startups(fund_config: dict) -> list[dict]:
    """Call Apify actor to scrape startup databases."""
    from apify_client import ApifyClient
    client = ApifyClient(APIFY_API_TOKEN)
    # TODO: configure actor and run
    return []


async def send_email(to: str, subject: str, body: str) -> bool:
    """Send email via SendGrid."""
    import sendgrid
    from sendgrid.helpers.mail import Mail
    sg = sendgrid.SendGridAPIClient(api_key=SENDGRID_API_KEY)
    message = Mail(from_email="noreply@venturepilot.ai", to_emails=to,
                   subject=subject, html_content=body)
    response = sg.send(message)
    return response.status_code == 202


async def post_twitter(text: str) -> bool:
    """Post a tweet via Tweepy."""
    import tweepy
    client = tweepy.Client(
        consumer_key=TWITTER_API_KEY, consumer_secret=TWITTER_API_SECRET,
        access_token=TWITTER_ACCESS_TOKEN, access_token_secret=TWITTER_ACCESS_SECRET
    )
    client.create_tweet(text=text)
    return True


async def create_calendar_event(title: str, start: str, end: str, attendees: list[str]) -> str:
    """Create a Google Calendar event and return event ID."""
    # TODO: implement with google-api-python-client
    return ""


async def generate_pdf(content: dict, output_path: str) -> str:
    """Generate a PDF report using ReportLab."""
    from reportlab.pdfgen import canvas
    c = canvas.Canvas(output_path)
    c.drawString(100, 750, str(content))
    c.save()
    return output_path
