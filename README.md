# Canvas Mark as Read

This script marks all unread items in your Canvas activity stream as read. This includes announcements, discussions, conversations, and submissions.

## Why another script?

I tried all of the other scripts that I could find to mark everything as read in Canvas, but none of them were able to mark *all* the notifications as read, so I wrote this script.

## Prerequisites

- Python 3
- `requests` library

You can install the `requests` library using pip:

```bash
pip install requests
```

## Usage

1.  **Get your Canvas API token.** Log into Canvas and navigate to Account > Settings. Scroll down to "Approved Integrations" and click "New Access Token". Leave the expiration field blank and enter something for the purpose. Copy and paste the token that is generated.
2.  **Edit the script.** Open `canvas_mark_as_read.py` and replace `"your_token_goes_here"` with your actual Canvas API token. You may also need to change `MY_DOMAIN` to your institution's Canvas URL.
3.  **Run the script.**

    ```bash
    python3 canvas_mark_as_read.py
    ```

The script will then connect to the Canvas API and mark all your unread items as read.