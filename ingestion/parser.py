import tree_sitter_python as tspython
from tree_sitter import Language, Parser

from custom_dataclass import Symbol


class PyParser:
    py_parser = Parser(Language(tspython.language()))

    def __init__(self):
        self.symbols = []
        self._scope_stack = []

    def get_node_type(self, node):

        if node.type == "class_definition":
            return "class"

        if node.type == "function_definition":
            parent = node.parent

            if parent and parent.type == "block":
                parent = parent.parent

            if parent and parent.type == "class_definition":
                return "method"

            return "function"

        return "module"

    def get_name(self, node):
        name_node = node.child_by_field_name("name")

        if name_node:
            return name_node.text.decode("utf-8")

        return None

    def _is_symbol_node(self, node):
        return node.type in {
            "class_definition",
            "function_definition",
        }

    def build_symbol(self, node, file_path):

        symbol_type = self.get_node_type(node)

        if symbol_type == "module":
            return None

        name = self.get_name(node)

        if not name:
            return None

        return Symbol(
            symbol_type=symbol_type,
            name=name,
            qualified_name=".".join(self._scope_stack),
            file_path=str(file_path),
            start_line=node.start_point.row + 1,
            end_line=node.end_point.row + 1,
            source=node.text.decode("utf-8"),
        )

    def walk(self, node, file_path):
        """
        Recursively traverse the AST while maintaining the
        current lexical scope.
        """

        entered_scope = False

        if self._is_symbol_node(node):
            name = self.get_name(node)

            if name:
                self._scope_stack.append(name)
                entered_scope = True

        symbol = self.build_symbol(node, file_path)

        if symbol:
            self.symbols.append(symbol)

        for child in node.children:
            self.walk(child, file_path)

        if entered_scope:
            self._scope_stack.pop()

    def extract_symbols(self, file):
        """
        Opens and reads the file.
        Parses the code and extracts all symbols.
        """
        with open(file, "r") as f:
            code = f.read()

        tree = self.py_parser.parse(code.encode("utf-8"))

        self.walk(tree.root_node, file)

    def parse_files(self, file_list):
        """
        Loops through every file and extracts symbols.
        """
        self.symbols = []

        for file in file_list:
            self._scope_stack.clear()
            self.extract_symbols(file)

        return self.symbols
