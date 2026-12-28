"""Waits for one long read query, so that continuo stops the node during it.

The query sleeps for twenty minutes and the node's task timeout is one minute:
see contracts/probe_long_query.odcs.yaml.
"""


def run(ctx):
    return ctx.read("slow")
