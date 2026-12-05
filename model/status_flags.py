#!/usr/bin/env python3
"""The "unofficial game status" flag on score_week.py's scored players. DISPLAY ONLY (from 2026-12-04).

Why: at the 2026 week 13 thu run, Antonio Williams (WAS) was ranked #7 by the shadow model and listed as an available
free agent, while ESPN had him OUT and Yahoo had him O (meniscus surgery, reported that Monday). The official report
(nflverse) had no game status for him yet -- most teams publish them on Friday -- and the pool rule decides on the
official report only. The run saw the disagreement (run_config_json -> injury.disagreements) but showed it nowhere.
Bam Knight and Kimani Vidal (ESPN Doubtful) were in the same position.

THE FLAG. A scored player is flagged when ESPN's or Yahoo's game status is MORE severe than his status on the official
NFL injury report (nflverse), on the scale reserve/IR > Out > Doubtful > Questionable > none. ESPN DAY_TO_DAY and
Yahoo GTD/DTD count as Questionable. Yahoo NA ("Inactive: Coach's Decision or Not on Roster") is a roster status,
routine for practice-squad players, not a game status: it counts as none here. An unknown code counts as none.

SOURCES -- only what the run already captured, nothing fetched here:
  ESPN      injuryStatus from the roster-% snapshot the run used (injuries.designations_record's espn_raw).
  Yahoo     the statuses the run collected for pool rule v4 (yahoo_status.collect): its own league read for free
            agents and waivers, and for rostered players the newest daily league roster snapshot before the run.
  official  the nflverse report the run's Out/Doubtful rule used (designations_record's report_status). When that
            report wasn't the rule's source (ESPN fallback, unavailable, skipped) nothing is flagged.
A source that wasn't captured, or doesn't list the player, is left out of his line.

It changes no score, rank, pool, pool rule, pick or verification: score_week.py adds it to the record under its own
key (UNOFFICIAL_KEY) after the pool is final, and only the two markdown tables read it back.
"""

UNOFFICIAL_KEY = "unofficial_status"          # the record key in the prediction JSON (display only)
RULE_KEY = "unofficial_status_rule"           # the top-level summary key (display only)
TITLE = "## Unofficial game status (display only)"
NOTE = ("_ESPN's or Yahoo's game status was more severe than the official NFL injury report (nflverse) when this was "
        "generated: ESPN from the run's roster-% snapshot, Yahoo from the run's own league read (free agents and "
        "waivers) or the morning's league roster snapshot (rostered players). The official report alone decides the "
        "Out/Doubtful pool rule. Display only: scores, ranks and the tracker's pool are unchanged._")
LEAGUE_NOTE = ("_Unofficial game status (ESPN or Yahoo more severe than the official report; see the main report's "
               "section):_")

SEVERITY = {"none": 0, "Questionable": 1, "Doubtful": 2, "Out": 3, "reserve": 4}
ESPN_LEVEL = {"ACTIVE": "none", "DAY_TO_DAY": "Questionable", "QUESTIONABLE": "Questionable", "DOUBTFUL": "Doubtful",
              "OUT": "Out", "INJURY_RESERVE": "reserve", "SUSPENSION": "reserve"}
ESPN_LABEL = {"ACTIVE": "no status", "DAY_TO_DAY": "Day-to-day", "QUESTIONABLE": "Questionable", "DOUBTFUL": "Doubtful",
              "OUT": "Out", "INJURY_RESERVE": "IR", "SUSPENSION": "Suspended"}
YAHOO_LEVEL = {"": "none", "Q": "Questionable", "GTD": "Questionable", "DTD": "Questionable", "D": "Doubtful",
               "O": "Out", "IR": "reserve", "IR-R": "reserve", "IR-NR": "reserve", "PUP": "reserve", "PUP-R": "reserve",
               "PUP-P": "reserve", "NFI": "reserve", "NFI-R": "reserve", "NFI-A": "reserve", "SUSP": "reserve",
               "CEL": "reserve", "EX": "reserve", "COVID-19": "reserve", "NA": "none"}
OFFICIAL_LEVEL = {"Out": "Out", "Doubtful": "Doubtful", "Questionable": "Questionable"}


def espn_level(code):
    return ESPN_LEVEL.get(code, "none")


def yahoo_level(code):
    return YAHOO_LEVEL.get(code, "none")


def official_level(status):
    return OFFICIAL_LEVEL.get((status or "").strip(), "none")


def flag(official, practice, espn=None, yahoo=None):
    """The flag dict, or None.
      official  his nflverse report status ('' / None = no game status yet)
      practice  his latest practice status on that report (DNP / Limited / Full), or None
      espn      ESPN's raw injuryStatus, or None when not captured / not listed
      yahoo     Yahoo's raw status ('' = no status), or None when not captured / not listed"""
    sources = []                                   # (name, raw code, label, level), ESPN first
    if espn is not None:
        sources.append(("ESPN", espn, ESPN_LABEL.get(espn, espn), espn_level(espn)))
    if yahoo is not None:
        sources.append(("Yahoo", yahoo, yahoo or "no status", yahoo_level(yahoo)))
    off = official_level(official)
    worse = [s for s in sources if SEVERITY[s[3]] > SEVERITY[off]]
    if not worse:
        return None
    top = max(worse, key=lambda s: SEVERITY[s[3]])  # max keeps the first of a tie: ESPN before Yahoo
    out = {"marker": f"{top[0]} {top[2]}", "level": top[3],
           "espn": espn, "yahoo": yahoo, "official": (official or "").strip() or None, "practice": practice or None}
    out["text"] = describe(out, sources)
    return out


def describe(f, sources):
    """e.g. 'ESPN Out, Yahoo O; official report: no game status yet (latest practice: DNP)'."""
    srcs = ", ".join(f"{name} {label}" for name, _code, label, _lvl in sources)
    official = f["official"] or "no game status yet"
    practice = f" (latest practice: {f['practice']})" if f["practice"] else ""
    return f"{srcs}; official report: {official}{practice}"


def flags_for(player_ids, injury_rule, yahoo_of):
    """{player_id: flag} for the players flagged among player_ids. injury_rule: the run's designations record
    (report_status and espn_raw are absent from older records and skipped runs: then nothing is flagged)."""
    report = injury_rule.get("report_status")
    if injury_rule.get("source") != "nflverse" or report is None:
        return {}
    espn = injury_rule.get("espn_raw")            # None: ESPN not captured for this run
    practice = injury_rule.get("practice") or {}
    out = {}
    for pid in player_ids:
        f = flag(report.get(pid), (practice.get(pid) or {}).get("status"),
                 espn.get(pid) if espn is not None else None, (yahoo_of or {}).get(pid))
        if f:
            out[pid] = f
    return out


def rule_summary(injury_rule, yahoo_of, flagged):
    """The top-level RULE_KEY entry: which sources were captured and how many players were flagged."""
    return {"display_only": True, "n_flagged": len(flagged),
            "official": injury_rule.get("source") if injury_rule.get("report_status") is not None else None,
            "espn": injury_rule.get("espn_raw") is not None, "yahoo": bool(yahoo_of)}


def inline_marker(record):
    """The inline marker for the Name column, '' when he isn't flagged."""
    f = record.get(UNOFFICIAL_KEY)
    return f" *({f['marker']})*" if f else ""


def section(records):
    """The main report's section for every flagged record among `records`; [] when none is flagged."""
    flagged = [r for r in records if r.get(UNOFFICIAL_KEY)]
    if not flagged:
        return []
    return ["", TITLE, "", NOTE, ""] + [f"- {r['name']} (#{r['rank']}): {r[UNOFFICIAL_KEY]['text']}" for r in flagged]
