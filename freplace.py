from re import sub, MULTILINE
from os.path import isfile
from sys import stderr
import argparse


def main(args):
    if args.patterns_from_file:
        patterns = validate_and_get_patterns_file_contents(args)
    else:
        patterns = args.patterns


    if args.repls_from_file:
       repls = validate_and_get_repls_file_contents(args)
    else:
        repls = args.repls

    # IMPORTANT: patterns and repls need to have same number of items. Otherwise exit with error
    if not (len(repls) == len(patterns)):
        print(
            "Patterns and repls need to have same number of items. Exiting with error",
            file=stderr
        )
        exit(1)

    if not isfile(args.file_path):
        print(
            f"{args.file_path} is not a file. Exiting with error.",
            file=stderr
        )
        exit(1)

    file_path = args.file_path
    with open(file_path, "r+") as f:
        new = replace_substr(f.read(), patterns, repls)

    with open(file_path, "w+") as f:
        f.write(new)


def validate_and_get_patterns_file_contents(args):
    if len(args.patterns) >= 2:
        print(
            "Patterns can't have a length equal or more than two when '--patterns_from_file' is turned on. Exiting with error.",
            file=stderr
        )
        exit(1)

    patterns_file_path = args.patterns[0]
    if not isfile(patterns_file_path):
        print(
            "Flag '--patterns-from-file' on however the passed file path is not valid. Exiting with error.",
            file=stderr
        )
        exit(1)

    if not (patterns_file_path.endswith(".txt") or patterns_file_path.endswith(".json")):
        print(
            "Patterns file is not txt or json. Exiting with error.",
            file=stderr
        )
        exit(1)

    if patterns_file_path.endswith(".txt"):
        with open(patterns_file_path, "r+") as f:
            patterns = f.readlines()
            for i in range(len(patterns)):
                patterns[i] = patterns[i].replace("\n", "")
    elif patterns_file_path.endswith(".json"):
        from json import load
        patterns = load(patterns_file_path).get("patterns")
        if patterns is None:
            print(
                "Did not found key 'patterns' on json file. Exiting with error.",
                file=stderr
            )
            exit(1)
    
    return patterns


def validate_and_get_repls_file_contents(args):
    if len(args.repls) >= 2:
        print(
            "Repls can't have a length equal or more than two when '--patterns_from_file' is turned on. Exiting with error.",
            file=stderr
        )
        exit(1)

    repls_file_path = args.repls[0]
    if not isfile(repls_file_path):
        print(
            "Flag '--repls-from-file' on however the passed file path is not valid. Exiting with error.",
            file=stderr
        )
        exit(1)

    if not (patterns_file_path.endswith(".txt") or patterns_file_path.endswith(".json")):
        print(
            "Repl file must be txt or json. Exiting with error.",
            file=stderr
        )
        exit(1)

    if patterns_file_path.endswith(".txt"):
        with open(patterns_file_path, "r+") as f:
            patterns = f.readlines()
    elif patterns_file_path.endswith(".json"):
        from json import load
        repls = load(patterns_file_path).get("repls")
        if patterns is None:
            print(
                "Did not found key 'repls' on json file. Exiting with error.",
                file=stderr
            )
            exit(1)
    return repls


def replace_substr(f_str, patterns, repls):
    previous_f_str = f_str
    for i in range(len(patterns)):
       new_f_str = sub(fr"{patterns[i]}", repls[i], previous_f_str, flags=MULTILINE)
       if previous_f_str == new_f_str:
            print(
                f"No replacements were made with pattern {patterns[i]} and repl {repls[i]}"
            )
       previous_f_str = new_f_str
    return new_f_str


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "file_path",
        help="The file that will have its content replaced."
    )
    parser.add_argument(
        "--patterns",
        help="Single string, strings separated by space or file path if '--patterns-from-file' is turned on that will match against the contents of the file. If list of patterns, then it must be same length as repls list.",
        nargs="+",
        required=True
    )
    parser.add_argument(
        "--repls",
        help="Single string, strings separated by space or file path if '--repls-from-file' is turned on that will be the new contents embedded into file. If list of repls, then it must be same length as patterns list.",
        nargs="+",
        required=True
    )
    parser.add_argument(
        "--patterns_from_file",
        action="store_true",
        help="Indicate that the patterns come from a file (txt or json)",
        default=False
    )
    parser.add_argument(
        "--repls_from_file",
        action="store_true",
        help="Indicate that the repls come from a file (txt or json)",
        default=False
    )
    args = parser.parse_args()

    main(args)

