import os
import story_generation, audio_processing, video_generation, facebook_posting, reddit_scrape, thumbnail_generation
from dotenv import load_dotenv

# API KEYS ENVIRONMENT RESOLUTION
load_dotenv()

# API_GEM_KEY = os.getenv("GEMINI_API_KEY")
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
IG_ACCOUNT_ID = os.getenv("IG_ACCOUNT_ID")
ACCESS_TOKEN = os.getenv("FB_ACCESS_TOKEN")
CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
USER_ID = str(os.getenv("REDDIT_USER_ID"))

# File path resolution
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Generated content
audio_file_path = os.path.join(project_root, "data", "rendered", "output.mp3")
processed_video_path = os.path.join(project_root, "data", "rendered", "output_with_subs.mp4")
thumbnail_image_path = os.path.join(project_root, "data", "rendered", "thumbnail_overlay.png")

# Static paths
reddit_logo_path = os.path.join(project_root, "data", "static", "images", "reddit_logo.png")
emoticons_path = os.path.join(project_root, "data", "static", "images", "bottom_emoticons.png")
music_path = os.path.join(project_root, "data", "static", "audio", "track1.mp3")
used_post_ids_path = os.path.join(project_root, "data", "scraped", "used_ids.txt")

static_video_path = os.path.join(project_root, "data", "static", "videos")
scraped_ids_path = os.path.join(project_root, "data", "scraped", "used_ids.txt")

cleansing_prompt = (
    "Given the following narrative, clean it up and rephrase it to be suitable for a narration style video. "
    "Avoids cliches (specifically no internet acronyms like AITA, "
    "or similar shorthand that voice-to-text might struggle with) replace them with full definition, "
    "Tweak slightly as needed so not directly traceable to post, Don't make the tone of the post lost, can keep cursing. "
    "ENSURE THIS TEXT IS SUMMARIZED IN 500 WORDS OR LESS, google TTS must be able to read in under 3 minutes"
    
    "Title: "
    "- State the title first and then separate it from the rest of the story using a ~"
    "- If the post title strictly has the string AITA - keep that in title as in Am I the asshole? "
    "- If the post title strictly has the string TIFU - keep that in title as in Today I Fucked Up "
    "- Make title clickbait/hooking if it isn't "

    "Remove: "
    "- Any subreddit names, ## or * in titles, or any emojis or other symbols that are from bolding/italics"

    "Do not include: "
    "- Any references in brackets or asides."

    "Just return the title as a string then on a new line the story text, you are a function call, these are parameters")

subreddit_list = [
    "AITAH",
    "AmItheAsshole",
    "EntitledPeople",
    "confessions",
    "NuclearRevenge",
    "TIFU",
    "entitledparents"]

stories = reddit_scrape.pull_top_posts("+".join(subreddit_list), CLIENT_ID, CLIENT_SECRET, USER_ID, 5, "year")

subreddit = ''
story_prompt = ''
for post in stories:
    if reddit_scrape.check_if_post_id_is_used(post.id, scraped_ids_path):
        story_prompt = cleansing_prompt + "Title: " + post.title + " Story: " + post.selftext
        subreddit = post.subreddit

        print(subreddit)
        print(post.title + "\n" + post.selftext)
        break
if not story_prompt:
    raise Exception("No unique story found")

# Generate and process story
resp = story_generation.gemini_call(story_prompt)
print(resp)

# Strip new title from story
index = resp.find("~")
if index != -1:
    title = resp[:index]
else:
    title = ""
resp = resp.replace("~", "")

# Audio generation
audio_processing.create_audio_file(resp, "output.mp3")

# Video generation
thumbnail_generation.create_text_rectangle_with_images(
    main_text=title,
    logo_path=reddit_logo_path,
    subreddit_text="r/" + str(subreddit),
    bottom_image_path=emoticons_path,
    output_path=thumbnail_image_path,
)

segments = audio_processing.transcribe_mp3(audio_file_path)
video_generation.generate_video(static_video_path, title, segments, audio_file_path, thumbnail_image_path, music_path,
                                output_path=processed_video_path)

# Reel posting
CAPTION = ("Follow for more!\n\n"
           "Tags:\n"
           "#RedditStories #StoryTime #TrueStories #ShortStories #ViralStories #Storytelling #LifeStories #InternetStories #Narration #TalesFromReddit")

reel_id = facebook_posting.upload_and_publish_reel(processed_video_path, CAPTION, IG_ACCOUNT_ID, ACCESS_TOKEN)
print("Published Reel ID:", reel_id)
