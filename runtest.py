import os
import sys

from django.core.management import execute_from_command_line


def main():
    argv = sys.argv[:]
    settings = os.environ.get("DJANGO_TEST_SETTING", "tests.project.test_settings")
    os.environ["DJANGO_SETTINGS_MODULE"] = settings
    execute_from_command_line(argv)


if __name__ == "__main__":
    main()
