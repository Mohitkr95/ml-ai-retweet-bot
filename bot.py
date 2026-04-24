"""
ML Math Bot - Educational AI content with images
Posts quality ML/AI math content every 4 hours with AI-generated relevant images.
Uses MiniMax API directly.
"""

import os
import logging
import random
import requests
from dotenv import load_dotenv

import tweepy

# Load .env file
load_dotenv(".env")

# ====== Configuration ======
CONSUMER_KEY = os.environ.get("CONSUMER_KEY")
CONSUMER_SECRET = os.environ.get("CONSUMER_SECRET")
ACCESS_TOKEN = os.environ.get("ACCESS_TOKEN")
ACCESS_TOKEN_SECRET = os.environ.get("ACCESS_TOKEN_SECRET")

MINIMAX_API_KEY = os.environ.get("OPENAI_API_KEY")
MINIMAX_ENDPOINT = os.environ.get("ENDPOINT", "https://api.minimax.io/v1")
DRY_RUN = os.environ.get("DRY_RUN", "false").lower() == "true"
POST_INTERVAL_HOURS = 4
# ============================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def get_twitter_client():
    """Initialize X API client."""
    if not all([CONSUMER_KEY, CONSUMER_SECRET, ACCESS_TOKEN, ACCESS_TOKEN_SECRET]):
        raise ValueError("Missing Twitter credentials!")

    client = tweepy.Client(
        consumer_key=CONSUMER_KEY,
        consumer_secret=CONSUMER_SECRET,
        access_token=ACCESS_TOKEN,
        access_token_secret=ACCESS_TOKEN_SECRET,
    )
    logger.info("X API client initialized")
    return client


def generate_content():
    """Generate ML math educational content using MiniMax."""
    topics = [
        "Gradient Descent and Learning Rate",
        "Backpropagation in Neural Networks",
        "Cross-Entropy Loss Function",
        "Activation Functions (ReLU, Sigmoid, Tanh)",
        "Convolutional Neural Networks",
        "Recurrent Neural Networks",
        "Batch Normalization",
        "Dropout Regularization",
        "Adam Optimizer",
        "Attention Mechanism",
        "Transformers and Self-Attention",
        "Loss Landscape",
        "Feature Normalization",
        "Weight Initialization",
        "Pooling Layers",
        "LSTM and Gate Mechanisms",
        "Autoencoders",
        "Generative Adversarial Networks",
        "KL Divergence",
        "Maximum Likelihood Estimation",
        "Bias-Variance Tradeoff",
        "Information Gain",
        "Entropy in Decision Trees",
    ]

    topic = random.choice(topics)

    prompt = f"""You are an ML educator bot that creates engaging, educational tweets about machine learning mathematics.
Keep tweets under 280 characters. Use 1-2 emojis max. Be precise and educational.
Focus on the mathematical intuition, not marketing.

Create a tweet about: {topic}
Explain the key mathematical concept in 2-3 sentences. Include practical intuition.
End your response with [IMAGE: brief visual description] on the same line.
Only output the tweet text, nothing else."""

    try:
        response = requests.post(
            f"{MINIMAX_ENDPOINT}/text/chatcompletion_v2",
            headers={
                "Authorization": f"Bearer {MINIMAX_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "MiniMax-M2.7",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 2000,
                "temperature": 0.8,
            },
            timeout=60,
        )

        if response.status_code != 200:
            logger.error(f"MiniMax API error: {response.status_code} - {response.text}")
            return None, None

        result = response.json()

        # Extract content from response
        # With sufficient tokens, content is in "content" field; otherwise use reasoning_content
        raw_content = result["choices"][0]["message"].get("content", "")
        if not raw_content or len(raw_content) < 10:
            raw_content = result["choices"][0]["message"].get("reasoning_content", "")

        if not raw_content:
            logger.error(f"Empty response from MiniMax")
            return None, None

        # Parse tweet and image prompt
        if "[IMAGE:" in raw_content:
            parts = raw_content.split("[IMAGE:")
            tweet_text = parts[0].strip()
            image_prompt = parts[1].replace("]", "").strip()
        else:
            # Use first 280 chars of reasoning content as tweet
            tweet_text = raw_content[:280].strip()
            image_prompt = f"mathematical diagram of {topic.lower()}"

        logger.info(f"Generated content about: {topic}")
        return tweet_text, image_prompt

    except Exception as e:
        logger.error(f"Content generation failed: {e}")
        import traceback
        traceback.print_exc()
        return None, None


def post_tweet(client, text):
    """Post tweet to X."""
    try:
        result = client.create_tweet(text=text)
        tweet_id = result.data["id"]
        logger.info(f"Posted tweet: {tweet_id}")
        return tweet_id
    except Exception as e:
        logger.error(f"Failed to post tweet: {e}")
        return None


def main():
    """Main bot entry point."""
    logger.info("=" * 50)
    logger.info("ML Math Content Bot started")
    logger.info("Model: MiniMax-M2.7")
    if DRY_RUN:
        logger.info("** DRY RUN MODE **")
    logger.info(f"Posting every {POST_INTERVAL_HOURS} hours")
    logger.info("=" * 50)

    client = get_twitter_client()

    # Generate content
    logger.info("Generating content...")
    tweet_text, image_prompt = generate_content()

    if not tweet_text:
        logger.error("No content generated, exiting")
        return

    logger.info(f"Tweet: {tweet_text}")
    logger.info(f"Image prompt: {image_prompt}")

    if DRY_RUN:
        logger.info("[DRY RUN] Would post tweet")
        return

    # Post tweet
    logger.info("Posting to Twitter...")
    tweet_id = post_tweet(client, tweet_text)

    if tweet_id:
        logger.info(f"Successfully posted tweet: {tweet_id}")
    else:
        logger.error("Failed to post tweet")


if __name__ == "__main__":
    main()