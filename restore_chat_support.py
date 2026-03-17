import sqlalchemy
from sqlalchemy import create_engine, text

DATABASE_URL = "mysql+pymysql://agent:agentpass@localhost:3307/agentdb"

def restore_chat_support():
    print("🛠️ Restoring Telegram Chat Support to Database...")
    try:
        engine = create_engine(DATABASE_URL)
        with engine.connect() as conn:
            # Check if columns exist before adding
            inspector = sqlalchemy.inspect(engine)
            existing_cols = [c['name'] for c in inspector.get_columns('leads')]
            
            if 'telegram_chat_id' not in existing_cols:
                print("Adding telegram_chat_id...")
                conn.execute(text("ALTER TABLE leads ADD COLUMN telegram_chat_id VARCHAR(100)"))
            
            if 'messages' not in existing_cols:
                print("Adding messages (JSON)...")
                conn.execute(text("ALTER TABLE leads ADD COLUMN messages JSON"))
                
            if 'source' not in existing_cols:
                print("Adding source...")
                conn.execute(text("ALTER TABLE leads ADD COLUMN source VARCHAR(100)"))
            
            conn.commit()
            print("✅ Database updated with Chat support columns.")
    except Exception as e:
        print(f"❌ Error during update: {e}")

if __name__ == "__main__":
    restore_chat_support()
