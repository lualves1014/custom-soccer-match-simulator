import math
import random
import traceback

DEFAULT_TEAM_A = "Portugal"
DEFAULT_TEAM_B = "Spain"

CUSTOM_RATING_A = 200
CUSTOM_RATING_B = 200
DEFAULT_AGGRESSION = 50

MATCHES_TO_SIMULATE = 1
NEUTRAL_VENUE = False

BASE_GOALS_PER_TEAM = 1.15
STAR_ADVANTAGE = 0.28
MAX_BLOWOUT_CAP = 20
HOME_FIELD_BOOST = 0.20
UPSET_FLOOR = 0.05

RED_CARD_STAR_PENALTY = 1.5
BLOWOUT_MIN_GAP = 3.0
BLOWOUT_BONUS_MIN = 1
BLOWOUT_BONUS_MAX = 5

# Format: "Team": (Rating, Hidden Aggression 0-100)
TEAM_LIST = {
    # Hidden local teams
    "Sussex": (255, 65),
    "Franklin": (250, 70),
    "Wantage": (210, 60),
    "Sparta": (205, 55),
    "Vernon": (190, 75),
    "Ogdensburg": (188, 65),
    "Newton": (175, 60),
    "Hopatcong": (160, 70),
    "Mid-D2": (150, 50),
    "Wallpack Ctr": (50, 40),

    # Secret 11.0 Boss Tier (254+, displays as 10+)
    "Spain": (258, 40),
    "France": (257, 45),
    "England": (255, 45),

    # Visible 10.5 Tier (248-253, displays as 10+)
    "Portugal": (253, 55),
    "Brazil": (252, 50),
    "Germany": (249, 45),

    # 10.0* Contender Tier (238-247)
    "Argentina": (247, 80),
    "Netherlands": (246, 60),
    "Morocco": (245, 65),
    "Italy": (244, 60),
    "Colombia": (243, 75),
    "Belgium": (242, 45),
    "Croatia": (240, 65),
    "Switzerland": (239, 50),
    "Norway": (239, 45),
    "Uruguay": (238, 85),
    "Japan": (238, 30),
    "Senegal": (238, 65),

    # 9.5* Upper-Mid Tier (228-237)
    "Denmark": (237, 45),
    "USA": (236, 55),
    "United States": (236, 55),
    "Austria": (236, 55),
    "Turkey": (236, 75),
    "Turkiye": (236, 75),
    "Mexico": (235, 70),
    "Sweden": (235, 50),
    "Ecuador": (234, 65),
    "Poland": (233, 60),
    "Canada": (233, 50),
    "Ukraine": (232, 60),
    "South Korea": (231, 45),
    "Korea Republic": (231, 45),
    "Algeria": (230, 70),
    "Egypt": (230, 60),
    "Ivory Coast": (230, 65),
    "Iran": (228, 65),
    "Paraguay": (228, 75),

    # 9.0* Mid Tier (218-227)
    "Scotland": (227, 70),
    "Australia": (226, 60),
    "Hungary": (226, 65),
    "Greece": (225, 65),
    "Czechia": (225, 60),
    "Wales": (225, 65),
    "DR Congo": (224, 65),
    "Peru": (221, 65),
    "Romania": (220, 60),
    "Bosnia": (219, 70),
    "Ireland": (219, 65),
    "Panama": (218, 75),

    # 8.5* Tier (208-217)
    "Ghana": (217, 65),
    "Saudi Arabia": (217, 55),
    "South Africa": (216, 55),
    "Tunisia": (215, 65),
    "Uzbekistan": (213, 55),
    "New Zealand": (212, 45),
    "Qatar": (210, 50),
    "Iceland": (209, 55),
    "Cape Verde": (209, 55),
    "Northern Ireland": (208, 65),

    # 8.0* Tier (198-207)
    "Finland": (206, 40),
    "Haiti": (206, 60),
    "Iraq": (205, 70),
    "Curacao": (203, 55),
    "Jordan": (202, 60),
    "Indonesia": (199, 60),

    # Lower-Mid & Developing Tiers (4.5* - 7.5*)
    "Bolivia": (194, 75),
    "Syria": (188, 65),
    "Thailand": (186, 50),
    "Luxembourg": (184, 60),
    "India": (176, 55),
    "Estonia": (172, 60),
    "Faroe Islands": (168, 65),
    "Tahiti": (162, 50),
    "Malta": (155, 60),
    "Moldova": (152, 65),
    "Andorra": (142, 75),
    "Gibraltar": (135, 65),

    # Bottom-of-the-World Challenge Teams (0.5* - 4.0*)
    "Liechtenstein": (124, 60),
    "Pakistan": (115, 65),
    "Sri Lanka": (108, 55),
    "Guam": (98, 50),
    "Seychelles": (92, 55),
    "Turks and Caicos": (82, 55),
    "US Virgin Islands": (74, 50),
    "British Virgin Islands": (68, 50),
    "Anguilla": (58, 55),
    "San Marino": (48, 65),
}

HIDDEN_TEAMS = {
    "sussex", "franklin", "wantage", "sparta", "vernon",
    "ogdensburg", "newton", "hopatcong", "mid-d2", "wallpack ctr"
}

WORLD_CUP_48 = [
    "Spain", "France", "England", "Portugal", "Brazil", "Germany",
    "Argentina", "Netherlands", "Morocco", "Italy", "Colombia", "Belgium",
    "Croatia", "Switzerland", "Norway", "Uruguay", "Japan", "Senegal",
    "Denmark", "USA", "Austria", "Turkey", "Mexico", "Sweden",
    "Ecuador", "Poland", "Canada", "Ukraine", "South Korea", "Algeria",
    "Egypt", "Ivory Coast", "Iran", "Paraguay", "Scotland", "Australia",
    "Hungary", "Czechia", "Wales", "DR Congo", "Peru", "Panama",
    "Ghana", "Saudi Arabia", "South Africa", "Tunisia", "Uzbekistan", "New Zealand"
]


def get_team_data(name, fallback_rating):
    lookup = {k.lower(): v for k, v in TEAM_LIST.items()}
    return lookup.get(name.strip().lower(), (fallback_rating, DEFAULT_AGGRESSION))


def get_canonical_name(name):
    lookup = {k.lower(): k for k in TEAM_LIST}
    return lookup.get(name.strip().lower(), name.strip())


def rating_to_stars(r):
    if r >= 254:
        return 11.0
    if r >= 248:
        return 10.5
    return max(0.5, 0.5 + 0.5 * math.floor((r - 48) / 10.0))


def format_star_display(stars):
    return "10+" if stars >= 10.5 else f"{stars:.1f}*"


def check_and_warn(name):
    lookup = {k.lower() for k in TEAM_LIST}
    if name.strip().lower() not in lookup:
        print('"' + name + '" is not on the list')
        public_teams = [
            f"{k} ({format_star_display(rating_to_stars(v[0]))})"
            for k, v in TEAM_LIST.items()
            if k.lower() not in HIDDEN_TEAMS
        ]
        print("Available teams:", ", ".join(public_teams))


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


def sim_match(star_home, star_away, agg_home=50, agg_away=50, is_neutral=False):
    red_home = random.random() < ((agg_home * 0.05) / 100.0)
    red_away = random.random() < ((agg_away * 0.05) / 100.0)
    eff_home = max(0.5, star_home - (RED_CARD_STAR_PENALTY if red_home else 0.0))
    eff_away = max(0.5, star_away - (RED_CARD_STAR_PENALTY if red_away else 0.0))
    gap = eff_home - eff_away
    home_bonus = 0.0 if is_neutral else HOME_FIELD_BOOST
    xg_home = max(UPSET_FLOOR, BASE_GOALS_PER_TEAM + (gap * STAR_ADVANTAGE) + home_bonus)
    xg_away = max(UPSET_FLOOR, BASE_GOALS_PER_TEAM - (gap * STAR_ADVANTAGE))
    goals_home = _poisson_goals(xg_home)
    goals_away = _poisson_goals(xg_away)
    if gap >= BLOWOUT_MIN_GAP and random.random() < ((agg_home * 0.05) / 100.0):
        goals_home += random.randint(BLOWOUT_BONUS_MIN, BLOWOUT_BONUS_MAX)
    elif -gap >= BLOWOUT_MIN_GAP and random.random() < ((agg_away * 0.05) / 100.0):
        goals_away += random.randint(BLOWOUT_BONUS_MIN, BLOWOUT_BONUS_MAX)
    return (goals_home, goals_away, red_home, red_away)


def sim_knockout_match(team_home, team_away, silent=False):
    r_h, agg_h = get_team_data(team_home, CUSTOM_RATING_A)
    r_a, agg_a = get_team_data(team_away, CUSTOM_RATING_B)
    s_h = rating_to_stars(r_h)
    s_a = rating_to_stars(r_a)
    g_h, g_a, red_h, red_a = sim_match(s_h, s_a, agg_h, agg_a, is_neutral=True)
    note = ""
    if g_h == g_a:
        eff_h = max(0.5, s_h - (RED_CARD_STAR_PENALTY if red_h else 0.0))
        eff_a = max(0.5, s_a - (RED_CARD_STAR_PENALTY if red_a else 0.0))
        gap = eff_h - eff_a
        g_h += _poisson_goals(max(0.12, (BASE_GOALS_PER_TEAM + gap * STAR_ADVANTAGE) * 0.33))
        g_a += _poisson_goals(max(0.12, (BASE_GOALS_PER_TEAM - gap * STAR_ADVANTAGE) * 0.33))
        note = " (AET)"
    if g_h == g_a:
        pen_h = sum(1 for _ in range(5) if random.random() < 0.75)
        pen_a = sum(1 for _ in range(5) if random.random() < 0.75)
        while pen_h == pen_a:
            if random.random() < 0.75:
                pen_h += 1
            if random.random() < 0.75:
                pen_a += 1
        winner = team_home if pen_h > pen_a else team_away
        note = f" (PENS {pen_h}-{pen_a})"
    else:
        winner = team_home if g_h > g_a else team_away
    if not silent:
        reds = []
        if red_h:
            reds.append(f"Red card to {team_home}")
        if red_a:
            reds.append(f"Red card to {team_away}")
        red_tag = " [" + " | ".join(reds) + "]" if reds else ""
        print(f"  {team_home} ({format_star_display(s_h)}) {g_h} - {g_a} {team_away} ({format_star_display(s_a)}){note}{red_tag} -> {winner} advances")
    return winner, f"{team_home} {g_h} - {g_a} {team_away}{note}"


def run_world_cup(field_teams=None, silent=False, target_team=None):
    field = list(field_teams) if field_teams else list(WORLD_CUP_48)
    if not silent:
        print("\n=== 48-TEAM WORLD CUP SIMULATOR ===")
    seeded = sorted(field, key=lambda t: get_team_data(t, 200)[0], reverse=True)
    pots = [seeded[i * 12:(i + 1) * 12] for i in range(4)]
    for pot in pots:
        random.shuffle(pot)
    group_names = [chr(ord("A") + i) for i in range(12)]
    groups = {g: [pots[p][i] for p in range(4)] for i, g in enumerate(group_names)}
    standings = {t: {"pts": 0, "gf": 0, "ga": 0} for t in field}
    if not silent:
        input("\nPress [Enter] to simulate Group Stage...")
    group_winners, runners_up, third_place = [], [], []
    for g_name in group_names:
        teams = groups[g_name]
        if not silent:
            print(f"\n--- GROUP {g_name} ---")
        for i, j in [(0, 1), (2, 3), (0, 2), (1, 3), (0, 3), (1, 2)]:
            t1, t2 = teams[i], teams[j]
            r1, agg1 = get_team_data(t1, 200)
            r2, agg2 = get_team_data(t2, 200)
            g1, g2, red1, red2 = sim_match(rating_to_stars(r1), rating_to_stars(r2), agg1, agg2, is_neutral=True)
            standings[t1]["gf"] += g1
            standings[t1]["ga"] += g2
            standings[t2]["gf"] += g2
            standings[t2]["ga"] += g1
            if g1 > g2:
                standings[t1]["pts"] += 3
            elif g2 > g1:
                standings[t2]["pts"] += 3
            else:
                standings[t1]["pts"] += 1
                standings[t2]["pts"] += 1
            if not silent:
                reds = [f"Red card to {t}" for t, r in ((t1, red1), (t2, red2)) if r]
                red_tag = " [" + " | ".join(reds) + "]" if reds else ""
                print(f"  {t1} {g1} - {g2} {t2}{red_tag}")
        ranked = sorted(teams, key=lambda t: (standings[t]["pts"], standings[t]["gf"] - standings[t]["ga"], standings[t]["gf"]), reverse=True)
        if not silent:
            parts = []
            for idx, t in enumerate(ranked):
                pts = standings[t]["pts"]
                gd = standings[t]["gf"] - standings[t]["ga"]
                parts.append(f"{idx+1}. {t} ({pts}pts, GD {gd:+d})")
            print("  Standings: " + " | ".join(parts))
        group_winners.append(ranked[0])
        runners_up.append(ranked[1])
        third_place.append(ranked[2])
    best_thirds = sorted(third_place, key=lambda t: (standings[t]["pts"], standings[t]["gf"] - standings[t]["ga"], standings[t]["gf"]), reverse=True)[:8]
    current_round = group_winners + runners_up + best_thirds
    random.shuffle(current_round)
    target_lower = target_team.lower() if target_team else None
    target_stage = "Group Stage"
    if target_lower and any(t.lower() == target_lower for t in current_round):
        target_stage = "Round of 32"
    final_line = ""
    for round_name, match_count in [("ROUND OF 32", 16), ("ROUND OF 16", 8), ("QUARTERFINALS", 4), ("SEMIFINALS", 2), ("WORLD CUP FINAL", 1)]:
        if not silent:
            input(f"\nPress [Enter] to simulate {round_name}...")
            print(f"\n=== {round_name} ===")
        next_round = []
        for m in range(match_count):
            winner, line = sim_knockout_match(current_round[m * 2], current_round[m * 2 + 1], silent=silent)
            next_round.append(winner)
            if round_name == "WORLD CUP FINAL":
                final_line = line
        current_round = next_round
        if target_lower and any(t.lower() == target_lower for t in current_round):
            if round_name == "ROUND OF 32":
                target_stage = "Round of 16"
            elif round_name == "ROUND OF 16":
                target_stage = "Quarterfinals"
            elif round_name == "QUARTERFINALS":
                target_stage = "Semifinals"
            elif round_name == "SEMIFINALS":
                target_stage = "Final"
            elif round_name == "WORLD CUP FINAL":
                target_stage = "Champion"
    champ = current_round[0]
    champ_stars = format_star_display(rating_to_stars(get_team_data(champ, 200)[0]))
    if not silent:
        print(f"\n=== WORLD CUP CHAMPION: {champ.upper()} ({champ_stars}) ===\n")
    return champ, target_stage, final_line


def run_wc_until_win():
    print("\n=== WORLD CUP: SIMULATE UNTIL 1 WIN ===")
    raw = input("Enter country or place to win the World Cup: ").strip()
    if not raw:
        print("Cancelled.")
        return
    check_and_warn(raw)
    target = get_canonical_name(raw)
    r_t, agg_t = get_team_data(target, CUSTOM_RATING_A)
    s_t = rating_to_stars(r_t)
    disp_t = format_star_display(s_t)

    field = list(WORLD_CUP_48)
    if not any(t.lower() == target.lower() for t in field):
        field[-1] = target
        print(f"Added {target} ({disp_t}) to the 48-team World Cup field (replacing New Zealand).")
    else:
        print(f"Tracking {target} ({disp_t}) in the 48-team World Cup field.")

    if r_t < 150:
        print("Note: Very low-rated teams (<150) can take thousands of World Cups to win.")
    confirm = input(f"Press [Enter] to start simulating until {target} wins (or [Q] to cancel): ").strip().lower()
    if confirm == "q":
        return

    stage_order = {
        "Group Stage": 0,
        "Round of 32": 1,
        "Round of 16": 2,
        "Quarterfinals": 3,
        "Semifinals": 4,
        "Final": 5,
        "Champion": 6,
    }
    attempts = 0
    best_stage = "Group Stage"
    finals_lost = 0
    semis_reached = 0
    knockouts_reached = 0

    while True:
        attempts += 1
        champ, stage, final_line = run_world_cup(field_teams=field, silent=True, target_team=target)
        if stage_order[stage] > stage_order[best_stage]:
            best_stage = stage
        if stage_order[stage] >= 1:
            knockouts_reached += 1
        if stage_order[stage] >= 4:
            semis_reached += 1
        if stage == "Final":
            finals_lost += 1
            print(f"  Cup #{attempts}: SO CLOSE! {target} lost in the Final ({final_line})")
        elif attempts % 50 == 0:
            print(f"  Simulated {attempts} World Cups... (Best run: {best_stage} | Knockouts: {knockouts_reached} | Finals lost: {finals_lost})")

        if champ.lower() == target.lower():
            print("\n==========================================")
            print(f"  {target.upper()} ({disp_t}) WON THE WORLD CUP!")
            print(f"  World Cups Simulated: {attempts}")
            print(f"  Final Score: {final_line}")
            print(f"  Knockout Appearances: {knockouts_reached} | Semis: {semis_reached} | Finals Lost: {finals_lost}")
            print("==========================================\n")
            break


def run_yt_counter(team_a, team_b):
    rating_a, agg_a = get_team_data(team_a, CUSTOM_RATING_A)
    rating_b, agg_b = get_team_data(team_b, CUSTOM_RATING_B)
    star_a, star_b = rating_to_stars(rating_a), rating_to_stars(rating_b)
    disp_a, disp_b = format_star_display(star_a), format_star_display(star_b)

    attempts = 0
    wins_a = 0
    wins_b = 0
    draws = 0
    goals_a_total = 0
    goals_b_total = 0

    print(f"\n=== YT CHALLENGE COUNTER: {team_a} ({disp_a}) vs {team_b} ({disp_b}) ===")
    while True:
        attempts += 1
        score_a, score_b, red_a, red_b = sim_match(star_a, star_b, agg_home=agg_a, agg_away=agg_b, is_neutral=NEUTRAL_VENUE)
        goals_a_total += score_a
        goals_b_total += score_b
        if score_a > score_b:
            wins_a += 1
        elif score_b > score_a:
            wins_b += 1
        else:
            draws += 1

        print(f"\n[Attempt #{attempts}]")
        if red_a:
            print(f"Red card to {team_a}")
        if red_b:
            print(f"Red card to {team_b}")
        print(f"{team_a} ({disp_a}) {score_a} - {score_b} {team_b} ({disp_b})")
        print(f"Series: {team_a} {wins_a}W - {draws}D - {wins_b}W {team_b} | Total Goals: {goals_a_total}-{goals_b_total}")

        print("\n[Enter] Next attempt | [A] Auto-sim until Team B wins | [R] Reset | [B] Back to main menu")
        cmd = input("> ").strip().lower()
        if cmd == "b":
            break
        elif cmd == "r":
            attempts = wins_a = wins_b = draws = goals_a_total = goals_b_total = 0
            print("Counter reset.")
        elif cmd == "a":
            while True:
                attempts += 1
                score_a, score_b, red_a, red_b = sim_match(star_a, star_b, agg_home=agg_a, agg_away=agg_b, is_neutral=NEUTRAL_VENUE)
                goals_a_total += score_a
                goals_b_total += score_b
                if score_a > score_b:
                    wins_a += 1
                elif score_b > score_a:
                    wins_b += 1
                else:
                    draws += 1
                    if attempts % 25 != 0:
                        print(f"  Attempt #{attempts}: DRAW! {team_a} {score_a} - {score_b} {team_b}")
                if attempts % 25 == 0 and score_b <= score_a:
                    print(f"  Attempt #{attempts}: {team_a} {score_a} - {score_b} {team_b} (Record: {wins_a}W-{draws}D-{wins_b}W)")
                if score_b > score_a:
                    print(f"\n=== UPSET COMPLETED ON ATTEMPT #{attempts}! ===")
                    if red_a:
                        print(f"Red card to {team_a}")
                    if red_b:
                        print(f"Red card to {team_b}")
                    print(f"{team_a} ({disp_a}) {score_a} - {score_b} {team_b} ({disp_b})")
                    print(f"Final Series: {team_a} {wins_a}W - {draws}D - {wins_b}W {team_b} | Total Goals: {goals_a_total}-{goals_b_total}\n")
                    break


def main():
    team_a = DEFAULT_TEAM_A
    team_b = DEFAULT_TEAM_B
    print("=== CUSTOM MATCH SIMULATOR ===")

    while True:
        rating_a, agg_a = get_team_data(team_a, CUSTOM_RATING_A)
        rating_b, agg_b = get_team_data(team_b, CUSTOM_RATING_B)
        star_a, star_b = rating_to_stars(rating_a), rating_to_stars(rating_b)
        disp_a, disp_b = format_star_display(star_a), format_star_display(star_b)
        print()
        for _ in range(MATCHES_TO_SIMULATE):
            score_a, score_b, red_a, red_b = sim_match(star_a, star_b, agg_home=agg_a, agg_away=agg_b, is_neutral=NEUTRAL_VENUE)
            if red_a:
                print(f"Red card to {team_a}")
            if red_b:
                print(f"Red card to {team_b}")
            print(f"{team_a} ({disp_a}) {score_a} - {score_b} {team_b} ({disp_b})")
        while True:
            print("\n[Enter] Simulate again | [C] Change teams | [X] Custom team | [W] World Cup | [U] WC Until 1 Win | [Y] YT Counter | [Q] Quit")
            choice = input("> ").strip().lower()
            if choice == "x":
                custom_name = input("Enter custom team name: ").strip()
                if not custom_name:
                    print("Cancelled - name cannot be empty.")
                else:
                    raw = input("Enter rating (3-digit like 235, or stars like 9.0): ").strip()
                    try:
                        val = float(raw)
                        if val <= 15.0:
                            if val >= 11.0:
                                custom_rating = 254
                            elif val >= 10.5:
                                custom_rating = 248
                            else:
                                custom_rating = int(round(48 + ((val - 0.5) / 0.5) * 10))
                        else:
                            custom_rating = int(round(val))
                        raw_agg = input(f"Enter aggression 0-100 (or Enter for {DEFAULT_AGGRESSION}): ").strip()
                        custom_agg = DEFAULT_AGGRESSION if not raw_agg else max(0, min(100, int(round(float(raw_agg)))))
                        TEAM_LIST[custom_name] = (custom_rating, custom_agg)
                        print(f"Saved {custom_name}: {custom_rating} ({format_star_display(rating_to_stars(custom_rating))}) - select it with [C]")
                    except ValueError:
                        print("Invalid input - custom team not saved.")
            elif choice == "w":
                run_world_cup()
            elif choice == "u":
                run_wc_until_win()
            elif choice == "y":
                run_yt_counter(team_a, team_b)
            else:
                break
        if choice == "q":
            break
        elif choice == "c":
            new_a = input("Enter Team A name: ").strip()
            new_b = input("Enter Team B name: ").strip()
            if new_a:
                check_and_warn(new_a)
                team_a = new_a
            if new_b:
                check_and_warn(new_b)
                team_b = new_b


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        input("\nPress Enter to close...")
