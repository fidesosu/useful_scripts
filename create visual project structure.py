import os

def generate_file_structure(startpath, ignore_dirs=None, ignore_files=None):
    """
    Generates a beautiful text-based representation of a file structure
    starting from the given path, with correct vertical lines and options
    to ignore directories and files.
    """
    if ignore_dirs is None:
        ignore_dirs = ['.git', '__pycache__', '.venv', '.vscode', 'node_modules', 'dist', 'build', '.idea', '.DS_Store']
    if ignore_files is None:
        ignore_files = ['.DS_Store', 'Thumbs.db', 'desktop.ini', '.gitignore', '.env', '.npmrc', 'yarn.lock', 'package-lock.json', 'Pipfile.lock', 'pyproject.toml']

    structure_lines = []
    
    # This stack will keep track of whether each parent directory
    # is the last sibling in its own parent's list.
    # True means it's the last, so no more vertical line from its parent's branch.
    # False means there are more siblings, so a vertical line is needed.
    indent_guides = [] # Stores boolean for each level: True if last sibling, False otherwise

    # We need to explicitly print the startpath as the first line.
    structure_lines.append(f"{os.path.basename(startpath)}/")

    # os.walk yields (dirpath, dirnames, filenames)
    # dirnames is a list of subdirectories in dirpath
    # filenames is a list of non-directory files in dirpath
    # os.walk traverses in a top-down manner.
    
    # We use a custom walk to handle the depth and last_sibling status more precisely.
    # We'll put a tuple (path, depth, is_last_sibling) into a list to process.
    # Initializing with the root's children.
    
    # Get initial items (directories and files) directly under startpath
    initial_items = []
    try:
        all_items_in_root = sorted(os.listdir(startpath))
        for item in all_items_in_root:
            full_path = os.path.join(startpath, item)
            if os.path.isdir(full_path) and item not in ignore_dirs:
                initial_items.append({'type': 'dir', 'name': item, 'path': full_path})
            elif os.path.isfile(full_path) and item not in ignore_files:
                initial_items.append({'type': 'file', 'name': item, 'path': full_path})
    except OSError as e:
        # Handle cases where startpath might not be readable or accessible
        print(f"Error accessing {startpath}: {e}")
        return ""


    # Use a stack for BFS-like traversal to manage indentation properly
    # Each element in the stack will be (path, depth, is_last_sibling_at_this_level)
    # Start with immediate children of the root
    
    # To determine is_last_sibling correctly, we need to know all siblings at that level.
    # This structure is better handled by processing each level's contents.

    # Let's re-think the loop structure to process items level by level
    # or improve the os.walk loop's handling of `root` vs `children` lines.

    # The most reliable way to draw the tree with correct lines is often a recursive function
    # or a carefully managed iterative approach that knows all siblings at each level.

    # Let's re-implement with a more robust recursive approach that correctly builds the tree string.
    
    def _build_tree(current_path, current_indent, is_last_child_of_parent, accumulated_lines):
        # List all items (directories and files) in the current_path
        all_items = []
        try:
            items_in_current_path = sorted(os.listdir(current_path))
            for item in items_in_current_path:
                full_item_path = os.path.join(current_path, item)
                if os.path.isdir(full_item_path):
                    if item not in ignore_dirs:
                        all_items.append({'name': item, 'type': 'dir', 'path': full_item_path})
                elif os.path.isfile(full_item_path):
                    if item not in ignore_files:
                        all_items.append({'name': item, 'type': 'file', 'path': full_item_path})
        except OSError:
            # Skip unreadable directories
            return

        for i, item in enumerate(all_items):
            is_last_item = (i == len(all_items) - 1)
            
            # Determine the connector
            connector = '└── ' if is_last_item else '├── '

            # Build the prefix for the current item
            # The current_indent passed is for the *parent* of the current item.
            # So, for the current item, we extend the parent's indent.
            
            # The line character depends on whether the *grandparent* was a last child
            # (which means its branch ends, so use space instead of │)
            
            # For accurate line drawing, we need to build the prefix string based on the `is_last_child_of_parent`
            # status of *all* ancestors. This is what the `indent_guide` stack was trying to manage.
            
            # For a recursive function, we pass down the current_indent prefix and modify it.
            
            # The base prefix for the current item
            item_prefix = current_indent + connector

            if item['type'] == 'dir':
                # Add the directory line
                accumulated_lines.append(f"{item_prefix}{item['name']}/")
                
                # Determine the indent for children of this directory
                # If this directory is the last child of its parent,
                # its children's prefix should start with spaces where its branch ended.
                next_indent_segment = "    " if is_last_item else "│   "
                _build_tree(item['path'], current_indent + next_indent_segment, is_last_item, accumulated_lines)
            else: # It's a file
                accumulated_lines.append(f"{item_prefix}{item['name']}")


    # Start the recursive building process
    # The first level (children of startpath) has no special 'parent' indent, so pass an empty string.
    _build_tree(startpath, "", False, structure_lines) # The False is placeholder for startpath's last_child status

    return "\n".join(structure_lines)


if __name__ == "__main__":
    print("Enter the **absolute path** of the directory you want to map:")
    print("Example: `C:\\MyProject` (Windows) or `/home/user/documents` (Linux/macOS)")

    target_directory = input("Path: ").strip()

    if not os.path.isdir(target_directory):
        print(f"\n Error: The path `'{target_directory}'` is not a valid directory or does not exist.")
    else:
        print(f"\nMapping structure for: `{target_directory}`...")
        print("Ignoring common development directories and files (.git, node_modules, .env, etc.)")

        # You can customize these lists if needed
        default_ignore_dirs = ['.git', '__pycache__', '.venv', '.vscode', 'node_modules', 'dist', 'build', '.idea', '.mypy_cache', '.pytest_cache', '.gitattributes']
        default_ignore_files = ['.DS_Store', 'Thumbs.db', 'desktop.ini', '.gitignore', '.env', '.npmrc', 'yarn.lock', 'package-lock.json', 'Pipfile.lock', 'pyproject.toml', '.dockerignore', '.prettierignore', '.editorconfig', 'readme.md', 'Readme.md', 'LICENSE', 'Dockerfile']

        file_structure_text = generate_file_structure(target_directory,
                                                      ignore_dirs=default_ignore_dirs,
                                                      ignore_files=default_ignore_files)

        print(file_structure_text)
        print("------------------------------------")
        print("The file structure is printed above. Please copy it manually.")

        input("Press Enter to exit...")