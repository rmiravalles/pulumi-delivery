import pulumi_delivery as delivery

repo = delivery.GitHubSource(
    "repo",
    repository="rmiravalles/pulumi-delivery",
    branch="main",
    trigger=True
)

pipeline = delivery.Pipeline("shop")

dev = delivery.Stage("dev", pipeline=pipeline)
staging = delivery.Stage("staging", pipeline=pipeline, from_=[dev])
prod = delivery.Stage(
    "prod",
    pipeline=pipeline,
    from_=[staging],
    when=delivery.RuleArgs(kind="manual", description="Check staging before you ship to prod."),
)

for env, stage in {"dev": dev, "staging": staging, "prod": prod}.items():
    delivery.Stacks(
        env,
        stage=stage,
        stacks={
            "app": {"stack": f"shop-app/{env}", "source": repo, "directory": "app"},
        },
    )