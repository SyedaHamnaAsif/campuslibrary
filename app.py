import csv, io, os, sqlite3
from datetime import date, timedelta
from flask import Flask, render_template, request, redirect, abort, Response

FINE_PER_DAY = 20
LOAN_DAYS = 14

def create_app(db_path=None):
    app = Flask(__name__)
    path = db_path or os.getenv("DB_PATH", "library.db")

    def q(sql, args=()):
        con = sqlite3.connect(path)
        con.row_factory = sqlite3.Row
        with con:
            rows = con.execute(sql, args).fetchall()
        con.close()
        return rows

    q("CREATE TABLE IF NOT EXISTS books(id INTEGER PRIMARY KEY, title TEXT, author TEXT, category TEXT, copies INTEGER)")
    q("CREATE TABLE IF NOT EXISTS members(id INTEGER PRIMARY KEY, name TEXT, roll TEXT UNIQUE)")
    q("CREATE TABLE IF NOT EXISTS loans(id INTEGER PRIMARY KEY, book_id INT, member_id INT, due TEXT, returned TEXT)")

    if not db_path and not q("SELECT 1 FROM books"):  # sample data for the demo
        for b in [("Clean Code", "Robert C. Martin", "Software", 3),
                  ("The DevOps Handbook", "Gene Kim", "DevOps", 2),
                  ("Computer Networking", "Kurose and Ross", "Networks", 4),
                  ("Artificial Intelligence", "Russell and Norvig", "AI", 2)]:
            q("INSERT INTO books(title,author,category,copies) VALUES(?,?,?,?)", b)
        q("INSERT INTO members(name,roll) VALUES('Sample Student','S-001')")
        q("INSERT INTO loans(book_id,member_id,due) VALUES(2,1,?)", (str(date.today() - timedelta(days=3)),))

    def field(name):
        value = request.form.get(name, "").strip()
        if not value:
            abort(400)
        return value

    def available(book_id):
        r = q("SELECT copies-(SELECT COUNT(*) FROM loans WHERE book_id=b.id AND returned IS NULL) n FROM books b WHERE id=?", (book_id,))
        return r[0]["n"] if r else 0

    @app.get("/")
    def home():
        term = request.args.get("q", "").strip()
        books = q("""SELECT b.*, b.copies-COUNT(l.id) free FROM books b
            LEFT JOIN loans l ON l.book_id=b.id AND l.returned IS NULL GROUP BY b.id ORDER BY b.title""")
        shown = [b for b in books if term.lower() in f"{b['title']} {b['author']} {b['category']}".lower()]
        loans = []
        for r in q("""SELECT l.id, b.title, m.name, l.due FROM loans l JOIN books b ON b.id=l.book_id
                JOIN members m ON m.id=l.member_id WHERE l.returned IS NULL ORDER BY l.due"""):
            late = max((date.today() - date.fromisoformat(r["due"])).days, 0)
            loans.append(dict(r, late=late, fine=late * FINE_PER_DAY))
        popular = q("""SELECT b.title, COUNT(*) n FROM loans l JOIN books b ON b.id=l.book_id
            GROUP BY b.id ORDER BY n DESC LIMIT 5""")
        stats = [("Total copies", sum(b["copies"] for b in books)),
                 ("Available", sum(b["free"] for b in books)),
                 ("On loan", len(loans)),
                 ("Overdue", sum(1 for x in loans if x["late"]))]
        return render_template("index.html", title=os.getenv("APP_TITLE", "CampusLibrary"),
            books=shown, categories=sorted({b["category"] for b in books}), all_books=books, members=q("SELECT * FROM members ORDER BY name"),
            loans=loans, popular=popular, stats=stats, term=term, fines=sum(x["fine"] for x in loans))

    @app.post("/books")
    def add_book():
        copies = field("copies")
        if not copies.isdigit() or int(copies) < 1:
            abort(400)
        q("INSERT INTO books(title,author,category,copies) VALUES(?,?,?,?)",
          (field("title"), field("author"), field("category"), int(copies)))
        return redirect("/?msg=Book+added#books")

    @app.post("/members")
    def add_member():
        q("INSERT OR IGNORE INTO members(name,roll) VALUES(?,?)", (field("name"), field("roll")))
        return redirect("/?msg=Member+saved#members")

    @app.post("/loans")
    def issue():
        book, member = field("book_id"), field("member_id")
        days = request.form.get("days", str(LOAN_DAYS))
        days = int(days) if days in ("7", "14", "30") else LOAN_DAYS
        if available(book) < 1:
            abort(409, "No copies available")
        q("INSERT INTO loans(book_id,member_id,due) VALUES(?,?,?)",
          (book, member, str(date.today() + timedelta(days=days))))
        return redirect("/?msg=Book+issued#loans")

    @app.post("/loans/<int:loan_id>/return")
    def give_back(loan_id):
        q("UPDATE loans SET returned=? WHERE id=?", (str(date.today()), loan_id))
        return redirect("/?msg=Book+returned#loans")

    @app.post("/loans/<int:loan_id>/renew")
    def renew(loan_id):
        rows = q("SELECT due FROM loans WHERE id=? AND returned IS NULL", (loan_id,))
        if not rows or date.fromisoformat(rows[0]["due"]) < date.today():
            return redirect("/?msg=Overdue+books+cannot+be+renewed#loans")
        due = date.fromisoformat(rows[0]["due"]) + timedelta(days=7)
        q("UPDATE loans SET due=? WHERE id=?", (str(due), loan_id))
        return redirect("/?msg=Renewed+for+7+days#loans")

    @app.post("/books/<int:book_id>/delete")
    def delete_book(book_id):
        if q("SELECT 1 FROM loans WHERE book_id=?", (book_id,)):
            return redirect("/?msg=A+book+with+loan+history+cannot+be+deleted#books")
        q("DELETE FROM books WHERE id=?", (book_id,))
        return redirect("/?msg=Book+deleted#books")

    @app.get("/export.csv")
    def export():
        out = io.StringIO()
        w = csv.writer(out)
        w.writerow(["book", "member", "due", "returned"])
        for r in q("SELECT b.title, m.name, l.due, l.returned FROM loans l JOIN books b ON b.id=l.book_id JOIN members m ON m.id=l.member_id"):
            # stop spreadsheet apps treating typed text as a formula
            w.writerow(["'" + v if v and v[0] in "=+-@" else v for v in r])
        return Response(out.getvalue(), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment; filename=loans.csv"})

    @app.post("/members/<int:mid>/delete")
    def delete_member(mid):
        if q("SELECT 1 FROM loans WHERE member_id=? AND returned IS NULL", (mid,)):
            abort(409, "Return this member's books first")
        q("DELETE FROM members WHERE id=?", (mid,))
        return redirect("/#members")

    @app.get("/health")
    def health():
        return {"status": "ok", "version": os.getenv("APP_VERSION", "dev")}

    return app
