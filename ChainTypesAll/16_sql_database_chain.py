"""
16. SQLDatabaseChain - Query SQL databases using natural language
"""

from langchain.chains import SQLDatabaseChain
from langchain_openai import ChatOpenAI
from langchain_community.utilities import SQLDatabase
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os

load_dotenv()

Base = declarative_base()

class Product(Base):
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    category = Column(String(50))
    price = Column(Float)
    stock = Column(Integer)

def setup_database():
    """Create a sample SQLite database"""
    db_path = "sample_store.db"

    # Remove existing database
    if os.path.exists(db_path):
        os.remove(db_path)

    # Create engine and tables
    engine = create_engine(f'sqlite:///{db_path}')
    Base.metadata.create_all(engine)

    # Add sample data
    Session = sessionmaker(bind=engine)
    session = Session()

    products = [
        Product(name="Laptop", category="Electronics", price=999.99, stock=15),
        Product(name="Mouse", category="Electronics", price=29.99, stock=50),
        Product(name="Keyboard", category="Electronics", price=79.99, stock=30),
        Product(name="Desk Chair", category="Furniture", price=199.99, stock=10),
        Product(name="Monitor", category="Electronics", price=299.99, stock=20),
        Product(name="Webcam", category="Electronics", price=89.99, stock=25),
        Product(name="Standing Desk", category="Furniture", price=449.99, stock=8),
        Product(name="Headphones", category="Electronics", price=149.99, stock=35),
    ]

    session.add_all(products)
    session.commit()
    session.close()

    return db_path

def run_sql_database_chain():
    """SQLDatabaseChain example"""

    # Setup database
    db_path = setup_database()

    # Connect to database
    db = SQLDatabase.from_uri(f"sqlite:///{db_path}")

    # Initialize LLM
    llm = ChatOpenAI(temperature=0, model="gpt-3.5-turbo")

    # Create SQL chain
    db_chain = SQLDatabaseChain.from_llm(
        llm=llm,
        db=db,
        verbose=True,
        return_intermediate_steps=True
    )

    print("=== SQLDatabaseChain Example ===\n")

    # Natural language queries
    queries = [
        "How many products are in the Electronics category?",
        "What is the most expensive product?",
        "List all products with price less than $100",
        "What's the total value of all products in stock?",
        "Show me all furniture items"
    ]

    for query in queries:
        print(f"\n{'='*60}")
        print(f"Question: {query}")
        try:
            result = db_chain(query)
            print(f"Answer: {result['result']}")
            if 'intermediate_steps' in result:
                print(f"SQL Query: {result['intermediate_steps'][0]}")
        except Exception as e:
            print(f"Error: {e}")

    # Cleanup
    print(f"\n\nDatabase created at: {db_path}")
    print("You can explore it with any SQLite browser")

if __name__ == "__main__":
    run_sql_database_chain()
