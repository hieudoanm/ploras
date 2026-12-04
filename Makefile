SHELL := /bin/bash

.PHONY: install dev build lint test typecheck format clean

install:
	pnpm install

dev:
	pnpm dev

build:
	pnpm build

lint:
	pnpm lint

test:
	pnpm test

typecheck:
	pnpm typecheck

format:
	pnpm format

clean:
	rm -rf node_modules packages/landing/node_modules packages/landing/.next packages/landing/out .turbo
