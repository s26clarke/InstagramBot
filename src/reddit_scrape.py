import praw
from sympy import false


def pull_top_posts(subreddit, client_id, client_secret, user_agent, post_limit=10, time_filter="all"):
    reddit = praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=user_agent
    )
    top_posts = list(reddit.subreddit(subreddit).top(limit=post_limit, time_filter=time_filter))
    print(f"Retrieved {len(top_posts)} posts from r/{subreddit}")
    return top_posts


def check_if_post_id_is_used(id, log_file):
    with open(log_file, "a+") as f:
        f.seek(0)
        for line in f:
           if line.strip() == id:
               return False

        f.write(id + "\n")
        return True
    
