def calculate_risk(regex_results,
                   entropy_results):

    score = 0

    if regex_results:
        score += 60

    if entropy_results:
        score += 30

    return min(score, 100)
