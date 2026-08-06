def build_recommendations(records):
    results = []
    for record in records:
        score = record.internal * .35 + record.midterm * .45 + record.quiz * .20
        risk = (100 - record.attendance) * .35 + (100 - score) * .65
        priority = "High" if risk >= 40 else "Medium" if risk >= 25 else "Low"
        hours = 8 if priority == "High" else 5 if priority == "Medium" else 3
        results.append({"subject": record.subject.name, "attendance": round(record.attendance), "score": round(score), "risk": round(risk), "priority": priority, "recommended_hours": hours, "action": f"Spend {hours} focused hours this week; revise core concepts and complete one practice quiz."})
    return sorted(results, key=lambda item: item["risk"], reverse=True)

