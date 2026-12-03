"""Metrics computed from independent verification results."""
from collections import defaultdict

def aggregate(results):
    total=len(results)
    solved=sum(bool(x.get("resolved")) for x in results)
    by_level=defaultdict(lambda:{"attempted":0,"resolved":0})
    for row in results:
        level=str(row.get("level","unknown"))
        by_level[level]["attempted"]+=1
        by_level[level]["resolved"]+=bool(row.get("resolved"))
    for stats in by_level.values():
        stats["resolved_rate"]=round(stats["resolved"]/stats["attempted"],4) if stats["attempted"] else 0
    return {"attempted":total,"resolved":solved,"resolved_rate":round(solved/total,4) if total else 0,"by_level":dict(by_level)}
