"""Verbatim comment templates for NPS responses. {item} = product subcategory (lower case), {store} = store name."""

TEMPLATES = {
    ("Staff Knowledge", "Promoter"): [
        "The associate at {store} really knew their {item} and helped me pick the right one.",
        "Great advice from the gear specialist, felt like talking to a friend who hikes every weekend.",
        "Staff took the time to fit my boots properly. That's why I keep coming back.",
        "Super knowledgeable team, they talked me out of buying more than I needed.",
    ],
    ("Staff Knowledge", "Passive"): [
        "Staff were friendly but couldn't answer my technical questions about {item}.",
        "Had to wait a while for someone to help in the footwear area.",
    ],
    ("Staff Knowledge", "Detractor"): [
        "Nobody at {store} could help me with sizing. Ended up with the wrong {item}.",
        "The associate seemed new and didn't know the products at all.",
        "Couldn't find anyone to help, and the one person I found had no idea about fit.",
        "Staff keep changing every time I visit. No one knows the gear anymore.",
    ],
    ("Product Availability", "Promoter"): [
        "Found exactly the {item} I wanted in my size.",
        "Everything on my list was in stock.",
        "Great selection, especially of {item}.",
    ],
    ("Product Availability", "Passive"): [
        "Most things were in stock, but not the {item} I came for.",
        "Limited sizes left on the {item}.",
    ],
    ("Product Availability", "Detractor"): [
        "The {item} I needed was out of stock for weeks.",
        "Empty shelves at {store}. Had to buy elsewhere.",
        "Ordered online because the store had nothing in my size, and then it was late too.",
        "Third visit and still no {item} in stock.",
    ],
    ("Delivery Speed", "Promoter"): [
        "Order arrived in two days, well packed.",
        "Fast shipping and the tracking was accurate.",
        "Delivered earlier than promised, perfect for my trip.",
    ],
    ("Delivery Speed", "Passive"): [
        "Delivery took a few days longer than I hoped.",
        "Package was fine, shipping was average.",
    ],
    ("Delivery Speed", "Detractor"): [
        "My order took over a week to arrive and missed my trip.",
        "Shipping was way slower than promised and tracking didn't update.",
        "Delivery was late and nobody told me why.",
    ],
    ("Product Quality", "Promoter"): [
        "The {item} I bought is excellent quality, already used it on three trips.",
        "Ridgeline gear keeps holding up year after year.",
        "Quality is as good as the premium brands for less money.",
    ],
    ("Product Quality", "Passive"): [
        "The {item} I bought is okay for the price.",
        "Decent quality, nothing special.",
    ],
    ("Product Quality", "Detractor"): [
        "The {item} I bought fell apart way too quickly for the price.",
        "Quality has gone down, the {item} I got was defective.",
        "Stitching came loose after a month. Not what I expect from this store.",
    ],
    ("Product Quality|TrailPeak", "Promoter"): [
        "TrailPeak tent pitched in minutes and kept me dry. Love it.",
    ],
    ("Product Quality|TrailPeak", "Passive"): [
        "TrailPeak is light, but I noticed the seam tape lifting in one corner.",
        "Tent is fine so far, but I read about seam problems and I'm worried.",
    ],
    ("Product Quality|TrailPeak", "Detractor"): [
        "My TrailPeak tent leaked at the seams on the first rainy night.",
        "Seam tape on the TrailPeak peeled off after two nights. Expected better from Ridgeline.",
        "Returned my TrailPeak tent, the seams delaminated.",
        "TrailPeak tent failed in light rain, the seams were leaking.",
    ],
    ("Price & Value", "Promoter"): [
        "Fair prices and the member coupon helped.",
        "Good value during the sale.",
        "Prices are competitive and the loyalty rewards add up.",
    ],
    ("Price & Value", "Passive"): [
        "A bit pricey compared to online competitors.",
        "Would buy more if there were more sales.",
    ],
    ("Price & Value", "Detractor"): [
        "Too expensive for what you get.",
        "Found the same {item} cheaper elsewhere.",
    ],
    ("Store Experience", "Promoter"): [
        "Love the {store} store, easy to find things and a great vibe.",
        "Clean, well organized store with a great community board.",
        "Checkout was quick even on a busy Saturday.",
    ],
    ("Store Experience", "Passive"): [
        "Store was busy and a bit messy.",
        "Parking at {store} is tough on weekends.",
    ],
    ("Store Experience", "Detractor"): [
        "Long lines and only one register open.",
        "The store was understaffed and chaotic.",
    ],
    ("Returns Process", "Promoter"): [
        "Return was painless, no questions asked.",
        "Exchanged my {item} in two minutes.",
    ],
    ("Returns Process", "Passive"): [
        "Return took longer than expected to refund.",
    ],
    ("Returns Process", "Detractor"): [
        "Return process was a hassle and the refund took two weeks.",
    ],
    ("Checkout & App", "Promoter"): [
        "The app makes reordering easy.",
        "Smooth checkout and pickup was ready within an hour.",
    ],
    ("Checkout & App", "Passive"): [
        "The app is fine but search could be better.",
        "Pickup took longer than the app said.",
    ],
    ("Checkout & App", "Detractor"): [
        "The app crashed at checkout twice.",
        "My pickup order wasn't ready when I arrived.",
    ],
    ("Support Experience", "Promoter"): [
        "The support agent solved my issue in one call.",
        "Quick, friendly help on chat.",
    ],
    ("Support Experience", "Passive"): [
        "Got an answer eventually, but needed two contacts.",
    ],
    ("Support Experience", "Detractor"): [
        "Waited days for a response from customer care.",
        "Had to explain my problem three times to different agents.",
        "Case was closed without solving anything.",
    ],
}


def rows():
    out = []
    for (key, cat), texts in TEMPLATES.items():
        theme = key.split("|")[0]
        for i, t in enumerate(texts):
            out.append(dict(theme_key=key, comment_theme=theme, nps_category=cat, idx=i, n=len(texts), template=t))
    return out
