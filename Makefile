.DEFAULT_GOAL := help

COMMANDS := help setup dev build stop restart logs migrate seed check test test-unit test-api \
	test-functional test-bdd test-newman coverage openapi validate \
	up down functional-test functional-report sonar collectstatic shell clean reset

.PHONY: $(COMMANDS)

-include .env.sonar.env
export SONAR_TOKEN SONAR_HOST_URL RESET_DATA

$(COMMANDS):
	@bash scripts/dev.sh "$@"
