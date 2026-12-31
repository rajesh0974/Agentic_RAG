"""Rank class-scoped published notices alongside PDF evidence."""
import re
import numpy as np
from sqlalchemy import func, literal_column, select
from app.core.config import settings
from app.models import Notice


def matching_notices(db, user, question, model, threshold):
    terms = [word for word in re.findall(r"\w+", question.casefold()) if len(word) > 2]
    if not terms:
        return []
    config = literal_column("'simple'::regconfig")
    index = func.to_tsvector(config, Notice.title + literal_column("' '") + Notice.body)
    query = func.websearch_to_tsquery(config, " OR ".join(terms[:40]))
    statement = select(Notice).where(Notice.college == user.college, index.op("@@")(query))
    if user.role != "admin":
        statement = statement.where(Notice.department == user.department)
    if user.role in ("class_coordinator", "student"):
        statement = statement.where(Notice.class_assignment == user.class_assignment)
    notices = list(db.scalars(statement.order_by(func.ts_rank(index, query).desc()).limit(8)))
    if not notices:
        return []
    vectors = list(model.embed([question] + [n.title + "\n" + n.body for n in notices]))
    results = []
    for n, vector in zip(notices, vectors[1:]):
        similarity = float(np.dot(vectors[0], vector) / (np.linalg.norm(vectors[0]) * np.linalg.norm(vector)))
        if similarity >= threshold:
            results.append({"id": -n.id, "source": n.title, "page": 1, "text": n.body, "similarity": similarity})
    return results

