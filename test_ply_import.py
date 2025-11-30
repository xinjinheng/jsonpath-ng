print("Testing PLY import...")
try:
    import ply
    print(f"Successfully imported ply version: {ply.__version__}")
except ImportError as e:
    print(f"Failed to import ply: {e}")
    print("Please install ply first using: python -m pip install ply")

print("\nTesting ply.yacc import...")
try:
    import ply.yacc
    print("Successfully imported ply.yacc")
except ImportError as e:
    print(f"Failed to import ply.yacc: {e}")

print("\nTesting ply.lex import...")
try:
    import ply.lex
    print("Successfully imported ply.lex")
except ImportError as e:
    print(f"Failed to import ply.lex: {e}")
