# Pulumi Delivery Example

This repository is a minimal example of a Pulumi Delivery pipeline for a fictional `shop` application.

The delivery project defines three deployment stages:

```text
dev -> staging -> prod
```

The production stage is gated by a manual approval rule. A push to the configured GitHub source triggers the pipeline, while the production promotion must be explicitly approved.

## Repository Layout

```text
.
├── app/
│   └── Pulumi.yaml             # Example application project
└── delivery/
	├── __main__.py             # Pipeline, stages, and stack mapping
	├── Pulumi.yaml             # Delivery project configuration
	├── Pulumi.main.yaml        # Delivery stack configuration
	└── requirements.txt        # Python dependencies
```

`app/Pulumi.yaml` is a YAML Pulumi project named `shop-app`. It exposes an environment-specific URL using the stack name, for example `https://dev.shop.example.com`.

`delivery/__main__.py` is a Python Pulumi program named `shop-delivery`. It creates a GitHub source for `rmiravalles/pulumi-delivery` on the `main` branch, then maps the application project to these stacks:

| Stage | Application stack | Promotion |
| --- | --- | --- |
| `dev` | `shop-app/dev` | Starts the pipeline |
| `staging` | `shop-app/staging` | After `dev` |
| `prod` | `shop-app/prod` | After `staging`, with manual approval |

## Prerequisites

- [Pulumi CLI](https://www.pulumi.com/docs/install/) version 3.x
- Python 3 and `pip`
- A Pulumi account and access to Pulumi Deployments/Delivery
- Access to the configured GitHub repository if you change the source or register the pipeline

Check the CLI installation with:

```bash
pulumi version
```

## Deploy the Delivery Definition

Run the Pulumi program from the `delivery` directory:

```bash
cd delivery
pulumi login
pulumi stack select main
pulumi install
pulumi up
```

`pulumi install` creates the configured `venv` virtual environment and installs the dependencies from `requirements.txt`, including `pulumi_delivery`.

Review the proposed resources and confirm the update when prompted. The delivery stack creates the pipeline definition; it does not deploy the application stacks directly as part of this local `pulumi up`.

## Register the Delivery Pipeline

After the delivery definition is deployed, register it with Pulumi Delivery:

```bash
cd delivery
pulumi delivery register
```

To inspect the command options:

```bash
pulumi delivery register --help
```

Registration is preview-only and does not start a pipeline run. The configured GitHub source is the remote repository in `delivery/Pulumi.main.yaml`, so changes normally need to be pushed to the `main` branch before the delivery service can observe them.

## Run and Promote Changes

Once registered, a change to the configured GitHub source can start the pipeline. The expected progression is:

1. Deploy the application stack in `dev`.
2. Promote the same change to `staging` after `dev` completes.
3. Approve the manual production gate.
4. Promote the change to `prod`.

The production rule is defined in `delivery/__main__.py`:

```python
when=delivery.RuleArgs(
	kind="manual",
	description="Check staging before you ship to prod.",
)
```

## Useful Commands

Run these commands from `delivery` unless noted otherwise:

```bash
# Show the selected stack and its configuration
pulumi stack
pulumi config

# Preview changes to the delivery definition
pulumi preview

# Apply changes to the delivery definition
pulumi up

# Remove the delivery definition
pulumi destroy
```

The application project is intentionally minimal and does not create cloud resources. Its stack output is a representative URL for each environment.

## Customization

Update `delivery/Pulumi.main.yaml` to point at a different source repository, then adjust `delivery/__main__.py` if you need to change the branch, stages, approval rules, or application stack mapping. For a different application project, update the `source` and `directory` values in the `delivery.Stacks` configuration.

After changing the delivery program, run `pulumi up` again and re-register the delivery definition if the service requires registration to be refreshed.