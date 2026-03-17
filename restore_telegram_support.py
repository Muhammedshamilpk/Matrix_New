import sqlalchemy
from sqlalchemy import create_engine, text

DATABASE_URL = "mysql+pymysql://agent:agentpass@localhost:3307/agentdb"

def fix_telegram_cols():
    print("🛠️ Adding Telegram support columns back to Database...")
    try:
        engine = create_engine(DATABASE_URL)
        with engine.connect() as conn:
            # Check if columns exist before adding
            existing_cols = [c['name'] for c in sqlalchemy.inspect(engine).get_columns('leads')]
            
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
            print("✅ Database updated with Telegram support.")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    fix_telegram_cols()
