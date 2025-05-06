import database

def main():
    with database.Database() as db:
        print("info: %r" % db.info())
        db.initialize_db()

if __name__ == "__main__":
    main()