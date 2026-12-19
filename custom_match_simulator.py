import math
import random

DEFAULT_TEAM_A = "Portugal"
DEFAULT_TEAM_B = "Spain"

CUSTOM_RATING_A = 200
CUSTOM_RATING_B = 200

MATCHES_TO_SIMULATE = 1
NEUTRAL_VENUE = False

BASE_GOALS_PER_TEAM = 1.15
STAR_ADVANTAGE = 0.28
MAX_BLOWOUT_CAP = 8
HOME_FIELD_BOOST = 0.20
UPSET_FLOOR = 0.35

TEAM_LIST = {
    "Sussex": 255,
    "Franklin": 250,
    "Wantage": 210,
    "Sparta": 205,
    "Vernon": 190,
    "Ogdensburg": 188,
    "Newton": 175,
    "Hopatcong": 160,
    "Mid-D2": 150,
    "Wallpack Ctr": 50,
    "France": 257,
    "Portugal": 254,
    "Spain": 254,
    "England": 254,
    "Brazil": 252,
    "Germany": 250,
    "Italy": 248,
    "Argentina": 246,
    "Netherlands": 246,
    "Belgium": 242,
    "Sweden": 238,
    "Turkey": 237,
    "Turkiye": 237,
    "Croatia": 236,
    "Morocco": 236,
    "Norway": 236,
    "Colombia": 236,
    "Ivory Coast": 236,
    "Senegal": 236,
    "Uruguay": 236,
    "Denmark": 235,
    "Poland": 235,
    "Austria": 234,
    "USA": 233,
    "United States": 233,
    "Japan": 232,
    "Switzerland": 232,
    "Ukraine": 231,
    "Scotland": 229,
    "Czechia": 228,
    "Mexico": 228,
    "Algeria": 227,
    "Ecuador": 227,
    "South Korea": 227,
    "Korea Republic": 227,
    "Ghana": 226,
    "Canada": 225,
    "Hungary": 225,
    "Paraguay": 225,
    "DR Congo": 224,
    "Wales": 224,
    "Bosnia": 221,
    "Egypt": 221,
    "Ireland": 220,
    "Saudi Arabia": 219,
    "Iran": 217,
    "Romania": 216,
    "Tunisia": 214,
    "New Zealand": 212,
    "Iceland": 210,
    "Cape Verde": 209,
    "Panama": 209,
    "South Africa": 209,
    "Australia": 208,
    "Finland": 208,
    "Haiti": 208,
    "Uzbekistan": 208,
    "Northern Ireland": 206,
    "Qatar": 205,
    "Curacao": 204,
    "Indonesia": 201,
    "Jordan": 199,
    "Iraq": 193,
}


def get_team_rating(name, fallback_rating):
    lookup = {k.lower(): v for k, v in TEAM_LIST.items()}
    return lookup.get(name.strip().lower(), fallback_rating)


def rating_to_stars(r):
    if r >= 248:
        return 10.5
    return max(0.5, 0.5 + 0.5 * math.floor((r - 48) / 10.0))


def format_star_display(stars):
    return "10+" if stars >= 10.5 else f"{stars:.1f}*"


def _poisson_goals(expected_goals):
    limit = math.exp(-expected_goals)
    goals = 0
    p = 1.0
    while True:
        goals += 1
        p *= random.random()
        if p <= limit:
            break
    return min(goals - 1, MAX_BLOWOUT_CAP)


def sim_match(star_home, star_away, is_neutral=False, chaos_home=0, chaos_away=0):
    gap = star_home - star_away
    home_bonus = 0.0 if is_neutral else HOME_FIELD_BOOST

    xg_home = max(UPSET_FLOOR, BASE_GOALS_PER_TEAM + (gap * STAR_ADVANTAGE) + home_bonus)
    xg_away = max(UPSET_FLOOR, BASE_GOALS_PER_TEAM - (gap * STAR_ADVANTAGE))

    goals_home = max(0, _poisson_goals(xg_home) + chaos_home)
    goals_away = max(0, _poisson_goals(xg_away) + chaos_away)

    return (goals_home, goals_away)


if __name__ == "__main__":
    team_a = DEFAULT_TEAM_A
    team_b = DEFAULT_TEAM_B

    print("=== CUSTOM MATCH SIMULATOR ===")

    while True:
        rating_a = get_team_rating(team_a, CUSTOM_RATING_A)
        rating_b = get_team_rating(team_b, CUSTOM_RATING_B)

        star_a = rating_to_stars(rating_a)
        star_b = rating_to_stars(rating_b)
        disp_a = format_star_display(star_a)
        disp_b = format_star_display(star_b)

        print()
        for _ in range(MATCHES_TO_SIMULATE):
            score_a, score_b = sim_match(star_a, star_b, is_neutral=NEUTRAL_VENUE)
            print(f"{team_a} ({disp_a}) {score_a} - {score_b} {team_b} ({disp_b})")

        print("\n[Enter] Simulate again | [C] Change teams | [Q] Quit")
        choice = input("> ").strip().lower()

        if choice == "q":
            break
        elif choice == "c":
            new_a = input("Enter Team A name: ").strip()
            new_b = input("Enter Team B name: ").strip()
            if new_a:
                team_a = new_a
            if new_b:
                team_b = new_b
