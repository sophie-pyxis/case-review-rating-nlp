# Short names for `python3 tasks.py <task>`. Windows users can call tasks.py directly.
# These names are commands, not files, so make must always run them.
.PHONY: up test demo measure docs lint clean
# One rule serves all names; $@ is the name that was typed.
up test demo measure docs lint clean:
	@python3 tasks.py $@  # The at sign hides the command and shows only its output.
