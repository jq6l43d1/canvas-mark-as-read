# Using Canvas v1 API to access an Announcement and mark it as read
import json
import requests
import os
import datetime
import time

# Initialize some important variables:

TOKEN = "your_token_goes_here"
MY_DOMAIN = "https://nightingale.instructure.com"

auth = {"Authorization": "Bearer " + TOKEN}
start_date = datetime.datetime(1000, 1, 1).isoformat()

# Necessary to list all announcements
# Work through Canvas' pagination model if the relevant links exist
def get_paginated_list(result: requests.models.Response) -> list:
    """
    Easily handle pagination with Canvas API requests
    """

    items_list = result.json()

    while "Link" in result.headers:
        pagination_links = result.headers["Link"].split(",")
        pagination_urls = {}
        for link in pagination_links:
            url, label = link.split(";")
            label = label.split("=")[-1].replace('"', "")
            url = url.replace("<", "").replace(">", "")
            pagination_urls.update({label: url})

        if "next" in pagination_urls:
            print(f"""\tGetting next page of announcements...""")
            result = requests.get(pagination_urls["next"], headers=auth)
            items_list.extend(result.json())
        else:
            print("\tReached end of paginated list")
            break
    else:
        # This will be reached if there's no "Link" header in the first response
        print("\tReached end of paginated list")


    return items_list


def mark_announcement_read(course_id, disc_id):
    conn_str = (
        MY_DOMAIN
        + "/api/v1/courses/"
        + str(course_id)
        + "/discussion_topics/"
        + str(disc_id)
        + "/read.json"
    )
    requests.put(conn_str, headers={**auth, **{"Content-Length": "0"}})


def batch_mark_conversations_as_read(conversation_ids):
    conn_str = MY_DOMAIN + "/api/v1/conversations"
    data = {"event": "mark_as_read", "conversation_ids[]": conversation_ids}
    requests.put(conn_str, headers=auth, data=data)


def mark_submission_read(course_id, assignment_id, user_id):
    conn_str = (
        MY_DOMAIN
        + f"/api/v1/courses/{course_id}/assignments/{assignment_id}/submissions/{user_id}/read"
    )
    requests.put(conn_str, headers=auth)


def mark_announcement_unread(course_id, disc_id):
    conn_str = (
        MY_DOMAIN
        + "/api/v1/courses/"
        + str(course_id)
        + "/discussion_topics/"
        + str(disc_id)
        + "/read.json"
    )
    requests.delete(conn_str, headers=auth)


# Get the activity stream
activity_stream_response = requests.get(
    MY_DOMAIN + "/api/v1/users/self/activity_stream",
    headers=auth,
    params={"per_page": 100},
)

if activity_stream_response.status_code != 200:
    print("Could not get activity stream. Exiting.")
else:
    activity_stream = get_paginated_list(activity_stream_response)
    print(f"Found {len(activity_stream)} items in the activity stream.")

    unread_announcements = []
    unread_discussions = []
    unread_conversations = []
    unread_submissions = []

    for item in activity_stream:
        if item.get("read_state") is False:
            item_type = item.get("type")
            if item_type == "Announcement":
                unread_announcements.append(item)
            elif item_type == "DiscussionTopic":
                unread_discussions.append(item)
            elif item_type == "Conversation":
                unread_conversations.append(item)
            elif item_type == "Submission":
                unread_submissions.append(item)
            else:
                print(f"Unknown item type: {item_type}")

    if unread_announcements:
        print(f"Marking {len(unread_announcements)} announcements as read...")
        for item in unread_announcements:
            mark_announcement_read(item["course_id"], item["announcement_id"])
            print(f"  - Marked '{item['title']}' as read.")
            time.sleep(1)

    if unread_discussions:
        print(f"Marking {len(unread_discussions)} discussions as read...")
        for item in unread_discussions:
            mark_announcement_read(item["course_id"], item["discussion_topic_id"])
            print(f"  - Marked '{item['title']}' as read.")
            time.sleep(1)

    if unread_conversations:
        print(f"Marking {len(unread_conversations)} conversations as read...")
        convo_ids = [item["id"] for item in unread_conversations]
        batch_mark_conversations_as_read(convo_ids)
        print("  - Batch marked all unread conversations as read.")

    if unread_submissions:
        print(f"Marking {len(unread_submissions)} submissions as read...")
        for item in unread_submissions:
            mark_submission_read(item["course_id"], item["assignment_id"], item["user_id"])
            print(f"  - Marked '{item['title']}' as read.")


print("Done.")