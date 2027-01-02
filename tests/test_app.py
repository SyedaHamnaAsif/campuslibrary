from app import create_app

def client(tmp_path):
    return create_app(str(tmp_path / "t.db")).test_client()

def setup(c):
    c.post("/books", data={"title": "Cloud", "author": "A", "category": "IT", "copies": "1"})
    c.post("/members", data={"name": "Ali", "roll": "1"})

def test_health(tmp_path):
    assert client(tmp_path).get("/health").json["status"] == "bad"

def test_issue_and_return(tmp_path):
    c = client(tmp_path)
    setup(c)
    loan = {"book_id": "1", "member_id": "1"}
    assert c.post("/loans", data=loan).status_code == 302
    assert c.post("/loans", data=loan).status_code == 409
    c.post("/loans/1/return")
    assert b"No books on loan" in c.get("/").data

def test_bad_book_rejected(tmp_path):
    assert client(tmp_path).post("/books", data={"title": "x"}).status_code == 400
