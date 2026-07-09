def calculate_match(user, opportunity):

    score = 0

    for interest in user.interests:

        if interest.lower() in opportunity.title.lower():
            score += 50

        for tag in opportunity.tags:

            if interest.lower() in tag.lower():
                score += 30

    if score > 100:
        score = 100

    return score