import database

def main():
    with database.Database() as db:
        print("info: %r" % db.info())

if __name__ == "__main__":
    main()