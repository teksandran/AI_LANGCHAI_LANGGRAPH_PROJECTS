"""
Main demonstration file to run all LangChain chain examples
"""

import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def print_menu():
    """Print the main menu"""
    print("\n" + "="*70)
    print("LangChain - Complete List of Chain Types (24)")
    print("="*70)
    print("\nBASIC CHAINS:")
    print("  1. LLMChain")
    print("  2. SimpleSequentialChain")
    print("  3. SequentialChain")
    print("\nROUTER CHAINS:")
    print("  4. RouterChain")
    print("  5. MultiPromptChain")
    print("\nDOCUMENT CHAINS:")
    print("  6. RetrievalQAChain")
    print("  7. ConversationalRetrievalChain")
    print("  8. AnalyzeDocumentChain")
    print("\nDOCUMENT PROCESSING CHAINS:")
    print("  9. MapReduceDocumentsChain")
    print(" 10. StuffDocumentsChain")
    print(" 11. RefineDocumentsChain")
    print(" 12. RetrievalChain")
    print("\nSPECIALIZED CHAINS:")
    print(" 13. SummarizationChain")
    print(" 14. ConversationalChain")
    print(" 15. APIChain")
    print(" 16. SQLDatabaseChain")
    print("\nADVANCED CHAINS:")
    print(" 17. PALChain (Program-Aided LLM)")
    print(" 18. LLMMathChain")
    print(" 19. HypotheticalDocumentEmbedderChain (HyDE)")
    print(" 20. ConstitutionalChain")
    print("\nUTILITY CHAINS:")
    print(" 21. TransformChain")
    print(" 22. EmbeddingChain")
    print(" 23. ValidationChain / GuardrailChain")
    print(" 24. MultiInputChain")
    print("\nOTHER OPTIONS:")
    print("  0. Run all chains")
    print("  q. Quit")
    print("="*70)

def run_chain(choice):
    """Run the selected chain example"""
    try:
        # Use string format for module names with leading zeros
        module_names = {
            1: ('01_llm_chain', 'run_llm_chain'),
            2: ('02_simple_sequential_chain', 'run_simple_sequential_chain'),
            3: ('03_sequential_chain', 'run_sequential_chain'),
            4: ('04_router_chain', 'run_router_chain'),
            5: ('05_multi_prompt_chain', 'run_multi_prompt_chain'),
            6: ('06_retrieval_qa_chain', 'run_retrieval_qa_chain'),
            7: ('07_conversational_retrieval_chain', 'run_conversational_retrieval_chain'),
            8: ('08_analyze_document_chain', 'run_analyze_document_chain'),
            9: ('09_map_reduce_documents_chain', 'run_map_reduce_documents_chain'),
            10: ('10_stuff_documents_chain', 'run_stuff_documents_chain'),
            11: ('11_refine_documents_chain', 'run_refine_documents_chain'),
            12: ('12_retrieval_chain', 'run_retrieval_chain'),
            13: ('13_summarization_chain', 'run_summarization_chain'),
            14: ('14_conversational_chain', 'run_conversational_chain'),
            15: ('15_api_chain', 'run_api_chain'),
            16: ('16_sql_database_chain', 'run_sql_database_chain'),
            17: ('17_pal_chain', 'run_pal_chain'),
            18: ('18_llm_math_chain', 'run_llm_math_chain'),
            19: ('19_hyde_chain', 'run_hyde_chain'),
            20: ('20_constitutional_chain', 'run_constitutional_chain'),
            21: ('21_transform_chain', 'run_transform_chain'),
            22: ('22_embedding_chain', 'run_embedding_chain'),
            23: ('23_validation_chain', 'run_validation_chain'),
            24: ('24_multi_input_chain', 'run_multi_input_chain'),
        }

        if choice in module_names:
            module_name, function_name = module_names[choice]
            module = __import__(module_name)
            func = getattr(module, function_name)
            func()
        else:
            print("Invalid choice!")
            return False

        print("\n" + "="*70)
        print(f"Chain {choice} completed successfully!")
        print("="*70)
        return True

    except Exception as e:
        print(f"\nError running chain: {e}")
        import traceback
        traceback.print_exc()
        return False

def run_all_chains():
    """Run all chain examples"""
    print("\n" + "="*70)
    print("Running all 24 chain examples...")
    print("="*70 + "\n")

    for i in range(1, 25):
        print(f"\n{'*'*70}")
        print(f"Running Chain {i}...")
        print('*'*70)
        run_chain(i)
        input("\nPress Enter to continue to next chain...")

    print("\n" + "="*70)
    print("All chains completed!")
    print("="*70)

def main():
    """Main function"""
    print("\nWelcome to LangChain Chain Types Demo!")
    print("Make sure you have set your OPENAI_API_KEY in .env file")

    while True:
        print_menu()
        choice = input("\nEnter your choice: ").strip().lower()

        if choice == 'q':
            print("\nGoodbye!")
            sys.exit(0)
        elif choice == '0':
            run_all_chains()
        else:
            try:
                choice_num = int(choice)
                if 1 <= choice_num <= 24:
                    run_chain(choice_num)
                    input("\nPress Enter to continue...")
                else:
                    print("Please enter a number between 1 and 24")
            except ValueError:
                print("Invalid input! Please enter a number or 'q' to quit")

if __name__ == "__main__":
    main()
