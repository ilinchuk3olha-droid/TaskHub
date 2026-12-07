
import sys
import argparse
import click
import typer
import core
import commands


def repl():
    tasks = core.load_tasks()

    print("TaskHub")
    print("Напишіть 'help', щоб побачити які команди.")

    while True:
        user_action = input("\nTaskHub: ").strip().lower()

        if not commands.dispatch(tasks, user_action):
            break


def build_parser():
    parser = argparse.ArgumentParser(
        prog="python cli.py",
        description="TaskHub: керування завданнями."
    )

    sub = parser.add_subparsers(
        dest="command",
        required=True
    )

    sub.add_parser("show")
    sub.add_parser("completed")
    sub.add_parser("overdue")
    sub.add_parser("done")
    sub.add_parser("deadline")
    sub.add_parser("add")
    sub.add_parser("edit")
    sub.add_parser("delete")
    sub.add_parser("clear")
    sub.add_parser("count")
    sub.add_parser("backup")
    sub.add_parser("print")
    sub.add_parser("help")
    sub.add_parser("repl")

    return parser


def run_from_args(args):
    if args.command == "repl":
        repl()
        return

    tasks = core.load_tasks()
    commands.dispatch(tasks, args.command)


@click.group(help="TaskHub через Click.")
def click_cli():
    pass


@click_cli.command("show")
def click_show():
    commands.dispatch(core.load_tasks(), "show")


@click_cli.command("completed")
def click_completed():
    commands.dispatch(core.load_tasks(), "completed")


@click_cli.command("overdue")
def click_overdue():
    commands.dispatch(core.load_tasks(), "overdue")


@click_cli.command("add")
def click_add():
    commands.dispatch(core.load_tasks(), "add")


@click_cli.command("done")
def click_done():
    commands.dispatch(core.load_tasks(), "done")


@click_cli.command("deadline")
def click_deadline():
    commands.dispatch(core.load_tasks(), "deadline")


@click_cli.command("edit")
def click_edit():
    commands.dispatch(core.load_tasks(), "edit")


@click_cli.command("delete")
def click_delete():
    commands.dispatch(core.load_tasks(), "delete")


@click_cli.command("clear")
def click_clear():
    commands.dispatch(core.load_tasks(), "clear")


@click_cli.command("count")
def click_count():
    commands.dispatch(core.load_tasks(), "count")


@click_cli.command("backup")
def click_backup():
    commands.dispatch(core.load_tasks(), "backup")


@click_cli.command("print")
def click_print():
    commands.dispatch(core.load_tasks(), "print")


@click_cli.command("help")
def click_help():
    commands.dispatch(core.load_tasks(), "help")


@click_cli.command("repl")
def click_repl():
    repl()


typer_app = typer.Typer(help="TaskHub через Typer")


@typer_app.command("show")
def typer_show():
    commands.dispatch(core.load_tasks(), "show")


@typer_app.command("completed")
def typer_completed():
    commands.dispatch(core.load_tasks(), "completed")


@typer_app.command("overdue")
def typer_overdue():
    commands.dispatch(core.load_tasks(), "overdue")


@typer_app.command("add")
def typer_add():
    commands.dispatch(core.load_tasks(), "add")


@typer_app.command("done")
def typer_done():
    commands.dispatch(core.load_tasks(), "done")


@typer_app.command("deadline")
def typer_deadline():
    commands.dispatch(core.load_tasks(), "deadline")


@typer_app.command("edit")
def typer_edit():
    commands.dispatch(core.load_tasks(), "edit")


@typer_app.command("delete")
def typer_delete():
    commands.dispatch(core.load_tasks(), "delete")


@typer_app.command("clear")
def typer_clear():
    commands.dispatch(core.load_tasks(), "clear")


@typer_app.command("count")
def typer_count():
    commands.dispatch(core.load_tasks(), "count")


@typer_app.command("backup")
def typer_backup():
    commands.dispatch(core.load_tasks(), "backup")


@typer_app.command("print")
def typer_print():
    commands.dispatch(core.load_tasks(), "print")


@typer_app.command("help")
def typer_help():
    commands.dispatch(core.load_tasks(), "help")


@typer_app.command("repl")
def typer_repl():
    repl()


def main():
    if len(sys.argv) == 1:
        repl()
        return

    if sys.argv[1] == "click":
        click_cli(
            args=sys.argv[2:],
            prog_name="python cli.py click"
        )
        return

    if sys.argv[1] == "typer":
        typer_app(
            args=sys.argv[2:],
            prog_name="python cli.py typer"
        )
        return

    parser = build_parser()
    args = parser.parse_args()

    run_from_args(args)


if __name__ == "__main__":
    main()
