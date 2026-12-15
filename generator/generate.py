"""
Synthetic product data for a fictional AI app builder.

Creates 6 raw tables in data/raw/ as CSV:
    users, projects, prompts, generations, deployments, subscription_events

The data is messy on purpose, the way real event data is:
    - duplicate events (the same prompt or generation logged twice)
    - failed generations that were retried (several attempts per prompt)
    - timestamps in mixed formats and timezones
    - refunds that cancel a payment
    - internal test users (company email domain) mixed in with real users

Same seed = same data every time, so anyone can reproduce the results.

Run from the repo root:
    python generator/generate.py
"""

import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
from faker import Faker

SEED = 42
N_USERS = 3000
START = datetime(2026, 7, 1, tzinfo=timezone.utc)
END = datetime(2026, 10, 1, tzinfo=timezone.utc)  # 3 months
OUT = Path(__file__).resolve().parents[1] / "data" / "raw"

random.seed(SEED)
fake = Faker()
Faker.seed(SEED)

COUNTRIES = ["PT", "ES", "DE", "FR", "GB", "NL", "US", "BR", "SE", "IT"]
CHANNELS = ["organic", "paid_search", "referral", "social", "community"]
TEMPLATES = ["blank", "landing_page", "dashboard", "ecommerce", "saas_app", "portfolio"]
MODELS = ["model-large", "model-fast"]
PLANS = {"pro": 25.0, "teams": 50.0}
INTERNAL_DOMAIN = "appbuilder-internal.io"

# How likely a project on each template is to get deployed (some templates are harder)
DEPLOY_RATE = {"blank": 0.20, "landing_page": 0.55, "dashboard": 0.35,
               "ecommerce": 0.25, "saas_app": 0.18, "portfolio": 0.60}
# Generation failure rate by template (complex apps fail more)
FAIL_RATE = {"blank": 0.10, "landing_page": 0.06, "dashboard": 0.12,
             "ecommerce": 0.16, "saas_app": 0.22, "portfolio": 0.05}


def rand_time(start, end):
    return start + timedelta(seconds=random.randint(0, int((end - start).total_seconds())))


def messy_ts(ts):
    """Write a UTC timestamp the way different services log it."""
    r = random.random()
    if r < 0.70:
        return ts.strftime("%Y-%m-%dT%H:%M:%SZ")                       # clean UTC
    if r < 0.85:
        lisbon = ts.astimezone(timezone(timedelta(hours=1)))            # with an offset
        return lisbon.strftime("%Y-%m-%dT%H:%M:%S+01:00")
    if r < 0.95:
        return ts.strftime("%Y-%m-%d %H:%M:%S")                         # no timezone (UTC)
    return str(int(ts.timestamp()))                                     # unix seconds


users, projects, prompts, generations, deployments, subs = [], [], [], [], [], []
ids = {"p": 0, "pr": 0, "g": 0, "d": 0, "s": 0}


def next_id(kind, prefix):
    ids[kind] += 1
    return f"{prefix}_{ids[kind]:07d}"


for u in range(1, N_USERS + 1):
    user_id = f"usr_{u:05d}"
    internal = random.random() < 0.02
    signup = rand_time(START, END - timedelta(days=3))
    email = (f"{fake.user_name()}{u}@{INTERNAL_DOMAIN}" if internal
             else f"{fake.user_name()}{u}@{fake.free_email_domain()}")
    users.append({
        "user_id": user_id,
        "email": email,
        "signup_at": messy_ts(signup),
        "country": random.choice(COUNTRIES),
        "acquisition_channel": random.choice(CHANNELS),
    })

    # Engagement: most users try it briefly, a few become heavy builders
    engagement = random.choices(["bounce", "light", "regular", "power"], [0.30, 0.40, 0.22, 0.08])[0]
    n_projects = {"bounce": random.randint(0, 1), "light": random.randint(1, 2),
                  "regular": random.randint(2, 5), "power": random.randint(4, 12)}[engagement]
    if internal:
        n_projects = random.randint(5, 15)  # test accounts create lots of junk

    # Subscription journey
    upgrade_p = {"bounce": 0.01, "light": 0.05, "regular": 0.18, "power": 0.45}[engagement]
    paid_plan, paid_from = None, None
    if random.random() < upgrade_p:
        paid_plan = random.choices(["pro", "teams"], [0.8, 0.2])[0]
        paid_from = signup + timedelta(days=random.choice([0, 1, 2, 5, 10, 20, 35, 50]))
        if paid_from < END:
            subs.append({"subscription_event_id": next_id("s", "sev"), "user_id": user_id,
                         "event_type": "started", "plan": paid_plan,
                         "amount_eur": PLANS[paid_plan], "event_at": messy_ts(paid_from)})
            # Some refund within a week, some upgrade or churn later
            if random.random() < 0.05:
                t = paid_from + timedelta(days=random.randint(1, 6))
                if t < END:
                    subs.append({"subscription_event_id": next_id("s", "sev"), "user_id": user_id,
                                 "event_type": "refunded", "plan": paid_plan,
                                 "amount_eur": -PLANS[paid_plan], "event_at": messy_ts(t)})
            elif paid_plan == "pro" and random.random() < 0.10:
                t = paid_from + timedelta(days=random.randint(10, 60))
                if t < END:
                    subs.append({"subscription_event_id": next_id("s", "sev"), "user_id": user_id,
                                 "event_type": "upgraded", "plan": "teams",
                                 "amount_eur": PLANS["teams"], "event_at": messy_ts(t)})
            elif random.random() < 0.15:
                t = paid_from + timedelta(days=random.randint(15, 70))
                if t < END:
                    subs.append({"subscription_event_id": next_id("s", "sev"), "user_id": user_id,
                                 "event_type": "cancelled", "plan": paid_plan,
                                 "amount_eur": 0.0, "event_at": messy_ts(t)})
        else:
            paid_plan = None

    for _ in range(n_projects):
        project_id = next_id("p", "prj")
        created = rand_time(signup, min(END - timedelta(hours=1), signup + timedelta(days=60)))
        template = random.choice(TEMPLATES)
        projects.append({"project_id": project_id, "user_id": user_id, "template": template,
                         "project_name": fake.catch_phrase(), "created_at": messy_ts(created)})

        n_prompts = max(1, int(random.expovariate(1 / {"bounce": 2, "light": 6, "regular": 15,
                                                         "power": 30}[engagement])))
        t = created
        first_success = None
        for _ in range(n_prompts):
            t = t + timedelta(minutes=random.randint(1, 240) if random.random() < 0.8
                              else random.randint(600, 4000))
            if t >= END:
                break
            prompt_id = next_id("pr", "prm")
            row = {"prompt_id": prompt_id, "project_id": project_id, "user_id": user_id,
                   "prompt_chars": random.randint(20, 1200), "sent_at": messy_ts(t)}
            prompts.append(row)
            if random.random() < 0.015:          # duplicate event from a retry in the logger
                prompts.append(dict(row))

            # Generation attempts: retry up to 3 times while it fails
            g_t = t
            for attempt in range(1, 4):
                g_t = g_t + timedelta(seconds=random.randint(5, 90))
                failed = random.random() < FAIL_RATE[template]
                model = random.choices(MODELS, [0.7, 0.3])[0]
                tin, tout = random.randint(800, 9000), (0 if failed else random.randint(500, 12000))
                g = {"generation_id": next_id("g", "gen"), "prompt_id": prompt_id,
                     "attempt": attempt, "model": model,
                     "status": "failed" if failed else "success",
                     "tokens_in": tin, "tokens_out": tout,
                     "cost_usd": round((tin * 3 + tout * 15) / 1_000_000 * (1 if model == "model-large" else 0.25), 6),
                     "latency_ms": random.randint(1500, 45000),
                     "created_at": messy_ts(g_t)}
                generations.append(g)
                if random.random() < 0.01:
                    generations.append(dict(g))
                if not failed:
                    first_success = first_success or g_t
                    break

        # Deployment: needs at least one successful generation
        if first_success and random.random() < DEPLOY_RATE[template] * (1.3 if paid_plan else 1.0):
            dep_t = first_success + timedelta(hours=random.choice([0.5, 2, 6, 24, 72, 200, 500]))
            if dep_t < END:
                deployments.append({"deployment_id": next_id("d", "dep"), "project_id": project_id,
                                    "deployed_at": messy_ts(dep_t),
                                    "custom_domain": bool(paid_plan) and random.random() < 0.4,
                                    "environment": "production"})
                if random.random() < 0.3:  # some redeploy later
                    re_t = dep_t + timedelta(days=random.randint(1, 20))
                    if re_t < END:
                        deployments.append({"deployment_id": next_id("d", "dep"), "project_id": project_id,
                                            "deployed_at": messy_ts(re_t), "custom_domain": False,
                                            "environment": "production"})

OUT.mkdir(parents=True, exist_ok=True)
tables = {"users": users, "projects": projects, "prompts": prompts, "generations": generations,
          "deployments": deployments, "subscription_events": subs}
for name, rows in tables.items():
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"{name}.csv", index=False)
    print(f"{name:<20} {len(df):>8,} rows")
print(f"\nWritten to {OUT}")
