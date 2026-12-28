# reorganize.py
# Copyright (c) 2021 Dr. Rupert Rebentisch
# Licensed under the MIT license

import sys
from . import handle_filenames as hf
from . import cli as cli
from . import settings as set
from .persistency import PersistencyManager, is_markdown_file
from .markdown_links import destinations, note_id
from dataclasses import dataclass
from functools import partial
import re


@dataclass()
class Link:
    '''Object for representing a link between notes'''
    source: str
    description: str
    target: str


def generate_list_of_link_correction_commands(
        persistencyManager: PersistencyManager, unresolved=None, renames=()):
    """Plan edits against one inventory, after filename changes."""
    files = persistencyManager.get_list_of_filenames()
    # Preview must read today's files but resolve against the planned names.
    renamed = {cmd.old_filename: cmd.new_filename for cmd in renames}
    planned = [renamed.get(name, name) for name in files]
    targets = generate_dictionary(planned)
    existing = frozenset(planned)
    commands = {}

    def report(filename, reason, target):
        # MCP reserves stdout for JSON-RPC, even during a preview.
        print(f"{filename}: {reason} link target {target}", file=sys.stderr)
        if unresolved is not None:
            unresolved.append(dict(file=filename, reason=reason, target=target))

    for source, dest in _note_destinations(persistencyManager, files, report):
        if dest.filename in existing:
            continue
        identifier = note_id(dest.filename)
        if not identifier:
            report(source, 'malformed', dest.filename)
            continue
        if dest.shared_image:
            report(source, 'shared_image_reference', dest.filename)
            continue
        target = targets.get(identifier)
        if not target:
            reason = "ambiguous" if identifier in targets else "missing"
            report(source, reason, dest.filename)
            continue
        # Several links can share one reference definition.
        commands[source, dest.offset] = cli.Replace_command(
            source, dest.original, dest.with_filename(target), dest.offset)
    return [commands[key] for key in sorted(commands)]


def find_stale_links(persistency_manager: PersistencyManager):
    """List links to an outdated filename whose ID still has a unique note.

    After a complete reorganization this list is empty. Links whose ID is
    missing or ambiguous are not stale, because no current name is known.
    """
    files = persistency_manager.get_list_of_filenames()
    existing = frozenset(files)
    targets = generate_dictionary(files)
    stale = []
    for source, dest in _note_destinations(persistency_manager, files):
        current = targets.get(note_id(dest.filename))
        if current and dest.filename not in existing:
            stale.append(
                dict(file=source, target=dest.filename, current=current))
    return stale


def _note_destinations(manager, files, report=None):
    for filename in files:
        if manager.is_markdown_file(filename):
            content = manager.get_string_from_file_content(filename)
            wiki = partial(report, filename, 'wiki') if report else None
            for dest in destinations(content, on_wiki=wiki):
                yield filename, dest


def get_list_of_invalid_links(persistency_manager: PersistencyManager):
    files = persistency_manager.get_list_of_filenames()
    existing = frozenset(files)
    return [Link(source, dest.label, dest.filename)
            for source, dest in _note_destinations(persistency_manager, files)
            if dest.filename not in existing]


def get_list_of_links(persistency_manager: PersistencyManager):
    files = persistency_manager.get_list_of_filenames()
    return [Link(source, dest.label, dest.filename)
            for source, dest in _note_destinations(persistency_manager, files)]


def get_list_of_links_from_file(filename, lines_of_filecontent):
    """Return local links using the note basename for graph lookups."""
    return [Link(filename, dest.label, dest.filename)
            for dest in destinations(''.join(lines_of_filecontent))]


def attach_missing_orderings(file_name_list):
    """attaches the missing orderings to the notes in the file_name_list

    Files that are not Markdown (attachments) are skipped.
    """
    command_list = []
    for filename in filter(is_markdown_file, file_name_list):
        oldfilename = filename
        note = hf.create_Note(filename)
        if note.ordering == '':
            newfilename = hf.create_filename(
                '0_0', note.base_filename, note.id)
            command_list.append(cli.Rename_command(
                old_filename=oldfilename,
                new_filename=newfilename))
    return command_list


def attach_missing_ids(file_name_list):
    """Generates a list of commands to attach missing ids by renaming files

    Suppose we have the following list as input:

    ['5_10_Senescent_cells_9e051e2c4.md',
    '1_2_reframe_your_goal_as_a_learning_goal.md',
    '2_1a_render_md_files_with_python_and_flask_41e5a496c.md',
    '2_5_homebrew.md']

    Then the following command_list will be returned:

    [Rename_command('1_2_reframe_your_goal_as_a_learning_goal.md',
     '1_2_reframe_your_goal_as_a_learning_goal_7ae870951.md'),
    Rename_command('2_5_homebrew.md', '2_5_homebrew_fe38ebbaa.md')]

    Remark: The Ids are seeded with the timestamp. So the Ids will
    change with every new run of the program or test.
    Files that are not Markdown (attachments) are skipped.

    :param file_name_list: List of files in a given directory which might
        contain filenames with missing ids.
    :type file_name_list: list of strings
    :return: list of Rename_command objects.
    :rtype: list[Rename_command]

    ToDo:
    *   Implement mechanism to resolve hash collisions
    """
    command_list = []
    for filename in filter(is_markdown_file, file_name_list):
        oldfilename = filename
        note = hf.create_Note(filename)
        if note.id == '':
            file_id = hf.generate_id(filename)
            newfilename = hf.create_filename(
                note.ordering, note.base_filename, file_id)
            command_list.append(cli.Rename_command(
                old_filename=oldfilename,
                new_filename=newfilename))
    return command_list


def generate_dictionary(zettelkasten_list: list[str]):
    """Map stable IDs to filenames, marking ambiguous IDs with None."""
    targets = {}
    for filename in zettelkasten_list:
        identifier = note_id(filename)
        if identifier and filename.lower().endswith('.md'):
            targets[identifier] = filename if identifier not in targets else None
    return targets


def generate_tokenized_list(zettelkasten_list):
    """generates a list of tokens from a file list

    Suppose the list of filenames for input is:

    ['5_10_Senescent_cells_9e051e2c4.md',
    '1_2_reframe_your_goal_as_a_learning_goal_ab9df245b.md',
    '2_1a_render_md_files_with_python_and_flask_41e5a496c.md',
    '2_5_homebrew_282f521b1.md']

    Then the function will return:

    [[['5', '10'], '5_10_Senescent_cells_9e051e2c4.md'],
    [['1', '2'], '1_2_reframe_your_goal_as_a_learning_goal_ab9df245b.md'],
    [['2', '1a'], '2_1a_render_md_files_with_python_and_flask_41e5a496c.md'],
    [['2', '5'], '2_5_homebrew_282f521b1.md']]

    Files that are not Markdown (attachments) are skipped, so that they
    neither get renamed nor take up a number in the hierarchy.

    :param zettelkasten_list: the list of filennames
    :type zettelkasten_list: list
    :return: a list of list of ordering items and filenames
    :rtype: list
    """
    tokenized_list = []
    for filename in filter(is_markdown_file, zettelkasten_list):
        filename_components = hf.get_filename_components(filename)
        numbering_in_filename_and_filename = [
            re.split(r'_', filename_components[0]), filename]
        # if match:
        #    trunk_filen_name = match.group()
        tokenized_list.append(numbering_in_filename_and_filename)
    return tokenized_list


def corrections_elements(list_of_keys):
    """corrects numberings to canonical form

    Suppose you have named your files in one level
    and one subtree like as follows.

    ['1', '2', '4', '5', '5a', '6', '7', '8', '8a', '8b', '9']

    Then you get a dictionary which you can use
    to bring the numbers to a canonical form:

    {'1': '01',
    '2': '02',
    '4': '03',
    '5': '04',
    '5a': '05',
    '6': '06',
    '7': '07',
    '8': '08',
    '8a': '09',
    '8b': '10',
    '9': '11'}

    :param list_of_keys: numbering keys of one subtree and one level
    :type list_of_keys: list
    :return: what key to set for which original key to get
             a canonical numbering
    :rtype: dictionary
    """
    number_of_necessary_digits = len(str(len(list_of_keys)))

    # sort by the value of the leading number, so that
    # 8, 8a, 10, 11 is not sorted like 10, 11, 8, 8a
    def numeric_order(key):
        number, suffix = re.match(r'(\d*)(.*)', key, re.DOTALL).groups()
        return int(number or -1), suffix

    return {
        key: str(position).zfill(number_of_necessary_digits)
        for position, key in enumerate(
            sorted(list_of_keys, key=numeric_order), start=1)}


def generate_tree(tokenized_list):
    """generates a tree from a tokenized list

    Suppose we have the following files:

    ['1_first_topic_41b4e4f8f.md',
    '1_1_a_Thought_on_first_topic_2c3c34ff5.md',
    '1_2_another_Thought_on_first_topic_2af216153.md',
    '2_Second_Topic_cc6290ab7.md',
    '2_1_a_Thought_on_Second_Topic_176fb43ae.md']

    After tokenizing (which is done elsewhere)
    we get

    [[['1'], '1_first_topic_41b4e4f8f.md'],
    [['1', '1'], '1_1_a_Thought_on_first_topic_2c3c34ff5.md'],
    [['1', '2'], '1_2_another_Thought_on_first_topic_2af216153.md'],
    [['2'], '2_Second_Topic_cc6290ab7.md'],
    [['2', '1'], '2_1_a_Thought_on_Second_Topic_176fb43ae.md']]

    This is our input. generate_tree will do a recursion
    to form a tree like:

    [['1', '1_first_topic_41b4e4f8f.md',
        [['1', '1_1_a_Thought_on_first_topic_2c3c34ff5.md'],
        ['2', '1_2_another_Thought_on_first_topic_2af216153.md']]],
    ['2', '2_Second_Topic_cc6290ab7.md',
        [['1', '2_1_a_Thought_on_Second_Topic_176fb43ae.md']]]]

    If several notes share one ordering, they become consecutive siblings,
    sorted by filename. The first one keeps the notes below that ordering.

    :param tokenized_list: the tokenized list of hierchical files
    :type tokenized_list: list
    :return: structured tree
    :rtype: list
    """
    corrections_elements_dict = corrections_elements(
        sorted({x[0][0] for x in tokenized_list}))
    tree = []
    for tree_key in sorted(
            corrections_elements_dict, key=corrections_elements_dict.get):
        filenames = sorted(
            x[1] for x in tokenized_list if x[0] == [tree_key])
        sub_tokenized_list = [
            [x[0][1:], x[1]] for x in tokenized_list
            if x[0][0] == tree_key and len(x[0]) > 1]
        node = filenames[:1]
        if sub_tokenized_list:
            node.append(generate_tree(sub_tokenized_list))
        tree.append(node)
        # further notes with the same ordering become siblings
        tree.extend([filename] for filename in filenames[1:])
    number_of_necessary_digits = len(str(len(tree)))
    return [
        [str(position).zfill(number_of_necessary_digits)] + node
        for position, node in enumerate(tree, start=1)]


def isLeaf(node):
    if isinstance(node, list):
        if len(node) == 2:
            if isinstance(node[0], str) and isinstance(node[1], str):
                return True
            else:
                return False
        else:
            return False
    else:
        return False


def isLeafWithSubtree(node):
    if isinstance(node, list):
        if len(node) == 3:
            if (
                isinstance(node[0], str)
                and isinstance(node[1], str)
                and isinstance(node[2], list)
            ):
                return True
        else:
            return False
    else:
        return False


def isStructureNode(node):
    if isinstance(node, list):
        if len(node) == 2:
            if (isinstance(node[0], str)
                    and isinstance(node[1], list)):
                return True
            else:
                return False
        else:
            return False
    else:
        return False


def getChildNodesThatAreLeafs(node):
    child_nodes = []
    if isStructureNode(node):
        for pot_child_node in node[1]:
            if isLeaf(pot_child_node):
                child_nodes.append(pot_child_node[1])
            elif isLeafWithSubtree(pot_child_node):
                child_nodes.append(pot_child_node[1])
    elif isLeafWithSubtree(node):
        for pot_child_node in node[2]:
            if isLeaf(pot_child_node):
                child_nodes.append(pot_child_node[1])
            elif isLeafWithSubtree(pot_child_node):
                child_nodes.append(pot_child_node[1])
    return child_nodes


def flatten_tree_to_list(tree: list) -> list:
    """Wandelt einen hierarchischen Baum in eine flache, sortierte Liste um.

    Der Baum hat die Form (Beispiel):
    [['1', 'filename1.md', [['1', 'filename1_1.md'], ['2', 'filename1_2.md']]],
     ['2', 'filename2.md']]

    Die Ausgabe ist eine flache Liste in hierarchischer Reihenfolge:
    ['filename1.md', 'filename1_1.md', 'filename1_2.md', 'filename2.md']

    Eltern-Notizen erscheinen vor ihren Kind-Notizen.

    :param tree: Der hierarchische Baum aus generate_tree()
    :type tree: list
    :return: Flache Liste der Dateinamen in hierarchischer Reihenfolge
    :rtype: list
    """
    result = []
    for node in tree:
        if isLeaf(node):
            # Knoten hat Form: ['ordering', 'filename']
            result.append(node[1])
        elif isLeafWithSubtree(node):
            # Knoten hat Form: ['ordering', 'filename', [children]]
            result.append(node[1])
            result.extend(flatten_tree_to_list(node[2]))
        elif isStructureNode(node):
            # Knoten hat Form: ['ordering', [children]] - kein eigener Dateiname
            result.extend(flatten_tree_to_list(node[1]))
    return result


def get_hierarchy_links(tree, hierarchy_links=None):
    if hierarchy_links is None:
        hierarchy_links = []
    for node in tree:
        if isLeaf(node):
            pass
        elif isLeafWithSubtree(node):
            child_leafs = getChildNodesThatAreLeafs(node)
            for index in range(0, len(child_leafs)-1):
                hierarchy_links.append(
                    Link(
                        source=child_leafs[index],
                        description=set.DIRECT_SISTER_ZETTEL,
                        target=child_leafs[index + 1]
                    ))
            if len(child_leafs) > 0:
                hierarchy_links.append(
                    Link(
                        source=node[1],
                        description=set.DIRECT_DAUGHTER_ZETTEL,
                        target=child_leafs[0]
                    )
                )
            get_hierarchy_links(node[2], hierarchy_links)
        elif isStructureNode(node):
            child_leafs = getChildNodesThatAreLeafs(node)
            for index in range(0, len(child_leafs)-1):
                hierarchy_links.append(
                    Link(
                        source=child_leafs[index],
                        description=set.DIRECT_SISTER_ZETTEL,
                        target=child_leafs[index + 1]
                    ))
            get_hierarchy_links(node[1], hierarchy_links)
    return hierarchy_links


def reorganize_filenames(tree, path=None, final=None):
    if final is None:
        final = []
    if path is None:
        path = ''
    for node in tree:
        if isinstance(node, list):
            if isLeaf(node):
                final.append(
                    [path + node[0], node[1]])
            elif isLeafWithSubtree(node):
                final.append([path + node[0], node[1]])
                reorganize_filenames(
                    node[2], path=path + node[0] + '_', final=final)
            else:
                reorganize_filenames(node, path=path, final=final)
        else:
            path += node + '_'
    return final


def create_rename_commands(potential_changes_of_filenames):
    """creates the commands in an order that never overwrites a file

    Copies of a note may differ in their ordering only, so that a new name
    can still be in use by a file that has to be renamed first.
    """
    pending = {}
    for ordering, filename in potential_changes_of_filenames:
        old_ordering, base_filename, id = hf.get_filename_components(filename)
        if ordering != old_ordering:
            pending[filename] = f'{ordering}_{base_filename}_{id}.md'
    commands = []
    while pending:
        ready = [old for old, new in pending.items() if new not in pending]
        if not ready:
            # Leave files alone that could only be renamed in a circle.
            break
        for old in ready:
            commands.append(cli.Rename_command(
                old_filename=old, new_filename=pending.pop(old)))
    return commands
