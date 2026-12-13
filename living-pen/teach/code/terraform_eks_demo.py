#!/usr/bin/env python3
"""Terraform & AWS EKS in Production — companion demo for the Living Pen.

Original code written for this lesson (nothing copied from the book).
It models, in pure Python, the checks the book teaches:

  1. Terraform-plan validation (replacement danger, open CIDRs, pinning)
  2. EKS cluster configuration checks (endpoint, subnets, CIDR size, NAT)
  3. IAM policy verification (least privilege, IRSA/Pod Identity trust)
  4. Deployment rollout simulation (rolling update + PodDisruptionBudget)

All values are placeholders — no real AWS credentials, no real account
access, nothing touches AWS. Run:  python3 terraform_eks_demo.py
"""

import ipaddress
import re

# The book's own example placeholder account id (not a real credential).
EXAMPLE_ACCOUNT = "111122223333"
EXAMPLE_REGION = "ap-south-1"

# ---------------------------------------------------------------------------
# 1. Terraform-plan validation
# ---------------------------------------------------------------------------

# Resources whose replacement means downtime or data loss (book ch. 2, 4).
CRITICAL_RESOURCES = {
    "aws_db_instance",
    "aws_eks_cluster",
    "aws_s3_bucket",
    "aws_kms_key",
    "aws_elasticache_cluster",
}

# Symbols of `terraform plan` output (book ch. 2).
PLAN_SYMBOLS = {"+": "create", "-": "destroy", "~": "update",
                "-/+": "replace", "<=": "read"}


def classify_plan_change(symbol):
    """Map a plan symbol to its meaning; unknown symbols are rejected."""
    if symbol not in PLAN_SYMBOLS:
        raise ValueError("unknown plan symbol: %r" % symbol)
    return PLAN_SYMBOLS[symbol]


def validate_plan(changes):
    """Validate a list of plan changes.

    Each change is a dict: {"address", "type", "action"} where action is a
    plan symbol (+, -, ~, -/+). Returns a list of findings; a finding is a
    dict {"level": "error"|"warning", "message": ...}.

    Rules (book ch. 2, 4, 12):
      - replacing a critical resource is an ERROR (downtime / data loss);
      - destroying anything is at least a WARNING (confirm intent);
      - a plan that is empty means no drift and no change.
    """
    findings = []
    if not changes:
        return findings
    for ch in changes:
        action = classify_plan_change(ch["action"])
        if ch["action"] == "-/+":
            if ch["type"] in CRITICAL_RESOURCES:
                findings.append({
                    "level": "error",
                    "message": "replacement of critical %s (%s) means "
                               "downtime or data loss — review before apply"
                               % (ch["type"], ch["address"]),
                })
            else:
                findings.append({
                    "level": "warning",
                    "message": "replacement of %s (%s) — check "
                               "create_before_destroy" % (ch["type"], ch["address"]),
                })
        elif ch["action"] == "-":
            findings.append({
                "level": "warning",
                "message": "destroy of %s — confirm it is intended" % ch["address"],
            })
    return findings


def check_cidr_open(cidr_blocks, port=None):
    """Flag 0.0.0.0/0 ingress (book ch. 2/10/13: never open to the world).

    Returns findings; a 0.0.0.0/0 rule on port 22 or on the EKS public
    endpoint is an error, otherwise a warning.
    """
    findings = []
    for cidr in cidr_blocks:
        if cidr == "0.0.0.0/0":
            if port == 22:
                findings.append({"level": "error",
                                 "message": "SSH (22) open to 0.0.0.0/0 — "
                                            "never allow this"})
            else:
                findings.append({"level": "warning",
                                 "message": "ingress from 0.0.0.0/0 — "
                                            "restrict to office/VPN CIDRs"})
    return findings


def check_pinned(version_constraint):
    """A module/provider/chart version must be pinned (book ch. 4, 10).

    Accepts '~> 5.0', '= 1.13.0', 'v1.4.0' style pins; rejects '' / 'latest'.
    """
    if not version_constraint:
        return False
    v = str(version_constraint).strip().lower()
    if v in ("latest", "*", ">= 0"):
        return False
    return bool(re.match(r"^(~>|=|>=|v)?\s*\d+\.\d+", v))


# ---------------------------------------------------------------------------
# 2. EKS cluster configuration checks
# ---------------------------------------------------------------------------

def usable_ips(cidr):
    """Usable IPs in a subnet: AWS reserves 5 per subnet (book ch. 6)."""
    net = ipaddress.ip_network(cidr, strict=False)
    return net.num_addresses - 5


def check_vpc_layout(vpc_cidr, private_subnets, public_subnets, env):
    """Check the standard EKS VPC layout (book ch. 6).

    Findings: private subnets too small (< /19 usable), no public subnets
    for load balancers, CIDR overlap between envs is the caller's job.
    """
    findings = []
    for cidr in private_subnets:
        net = ipaddress.ip_network(cidr, strict=False)
        if net.prefixlen > 19:  # smaller than /19
            findings.append({
                "level": "error",
                "message": "private subnet %s too small (%d usable IPs) — "
                           "each pod uses a VPC IP; use /19 or larger"
                           % (cidr, usable_ips(cidr)),
            })
    if not public_subnets:
        findings.append({"level": "error",
                         "message": "no public subnets — ALBs and NAT "
                                    "gateways have nowhere to live"})
    if len(private_subnets) < 3:
        findings.append({"level": "warning",
                         "message": "fewer than 3 AZs — spread nodes "
                                    "across 3 AZs for reliability"})
    return findings


def check_cluster_endpoint(public_access, public_cidrs, private_access, env):
    """Check the EKS API endpoint (book ch. 7): never 0.0.0.0/0 in prod."""
    findings = []
    if public_access and "0.0.0.0/0" in public_cidrs:
        findings.append({"level": "error",
                         "message": "public endpoint open to 0.0.0.0/0 in "
                                    "%s — restrict to VPN/office IPs or go "
                                    "private only" % env})
    if not public_access and not private_access:
        findings.append({"level": "error",
                         "message": "endpoint unreachable: both public and "
                                    "private access are off"})
    return findings


def check_nat(env, nat_per_az, single_nat):
    """NAT cost vs availability (book ch. 6): prod needs one NAT per AZ."""
    if env == "prod" and not nat_per_az:
        return [{"level": "error",
                 "message": "prod with a single NAT gateway: one AZ failure "
                            "cuts internet for all private subnets"}]
    if env in ("dev", "stage") and nat_per_az:
        return [{"level": "warning",
                 "message": "NAT per AZ in %s costs ~3x — single NAT is "
                            "enough for non-prod" % env}]
    return []


def check_node_group(group, env):
    """Node-group sanity (book ch. 7): prod min >= 3, Spot tainted."""
    findings = []
    if env == "prod" and group.get("min_size", 0) < 3:
        findings.append({"level": "error",
                         "message": "prod node group %s min_size %d < 3 — "
                                    "cannot survive an AZ loss"
                                    % (group["name"], group["min_size"])})
    if group.get("capacity_type") == "SPOT" and not group.get("taints"):
        findings.append({"level": "warning",
                         "message": "Spot node group %s has no taint — "
                                    "stateless workloads only should land here"
                                    % group["name"]})
    if group.get("min_size", 0) > group.get("max_size", 0):
        findings.append({"level": "error",
                         "message": "node group %s min_size > max_size"
                                    % group["name"]})
    return findings


# ---------------------------------------------------------------------------
# 3. IAM policy verification
# ---------------------------------------------------------------------------

# What a node role is allowed to need — nothing more (book ch. 8).
NODE_ROLE_ALLOWED = {
    "AmazonEKSWorkerNodePolicy",
    "AmazonEC2ContainerRegistryReadOnly",
    "AmazonEKS_CNI_Policy",
    "AmazonSSMManagedInstanceCore",
}


def verify_iam_policy(policy):
    """Least-privilege check on an IAM policy document (book ch. 8, 13).

    Flags: Effect Allow with Action "*" or Resource "*", and any
    iam:*/s3:* style wildcard action. Returns findings.
    """
    findings = []
    for stmt in policy.get("Statement", []):
        if stmt.get("Effect") != "Allow":
            continue
        actions = stmt.get("Action", [])
        if isinstance(actions, str):
            actions = [actions]
        resources = stmt.get("Resource", [])
        if isinstance(resources, str):
            resources = [resources]
        for a in actions:
            if a == "*" or a.endswith(":*"):
                findings.append({"level": "error",
                                 "message": "wildcard action %r — narrow it "
                                            "to the exact actions needed" % a})
        if "*" in resources:
            findings.append({"level": "error",
                             "message": "Resource '*' — scope to the exact "
                                        "bucket / object ARNs"})
    return findings


def verify_trust_matches(trust_sub, namespace, service_account):
    """IRSA trust must name the exact namespace:serviceaccount (book ch. 8).

    trust_sub is the `sub` condition value, e.g.
    'system:serviceaccount:orders:orders-api'. A mismatch is the classic
    'Not authorized to perform sts:AssumeRoleWithWebIdentity' error.
    """
    expected = "system:serviceaccount:%s:%s" % (namespace, service_account)
    return trust_sub == expected


def verify_node_role(policies):
    """The node role must stay minimal (book ch. 8) — extra policies are a
    privilege leak to every pod that can reach the instance metadata."""
    extra = set(policies) - NODE_ROLE_ALLOWED
    if extra:
        return [{"level": "error",
                 "message": "node role carries extra policies %s — move "
                            "app permissions to per-workload IRSA/Pod "
                            "Identity roles" % sorted(extra)}]
    return []


# ---------------------------------------------------------------------------
# 4. Deployment rollout simulation
# ---------------------------------------------------------------------------

def simulate_rolling_update(replicas, max_surge, max_unavailable, pdb_min_available):
    """Simulate a rolling update, step by step (book ch. 11, 13).

    Rules: available replicas must never drop below pdb_min_available;
    at most max_unavailable may be down at once; at most max_surge extra
    pods may exist. Returns (steps, ok): steps is a list of
    (old, new, available) per step; ok is False if the PDB is violated.
    """
    steps = []
    old, new = replicas, 0
    available = replicas
    ok = True
    while new < replicas:
        # bring up surge pods first (new version), then take old ones down
        up = min(max_surge, replicas - new)
        new += up
        available = min(old + new, replicas + max_surge)
        down = min(max_unavailable, old)
        old -= down
        available = old + new
        if available < pdb_min_available:
            ok = False
        steps.append((old, new, available))
    return steps, ok


# ---------------------------------------------------------------------------
# Demo + self-tests
# ---------------------------------------------------------------------------

def main():
    print("== 1. plan validation ==")
    changes = [
        {"address": "aws_eks_cluster.this", "type": "aws_eks_cluster",
         "action": "-/+"},
        {"address": "aws_s3_bucket.logs", "type": "aws_s3_bucket",
         "action": "~"},
        {"address": "module.eks.aws_iam_role.node", "type": "aws_iam_role",
         "action": "+"},
    ]
    for f in validate_plan(changes):
        print(" ", f["level"].upper(), "-", f["message"])
    print("  symbols:", {s: classify_plan_change(s) for s in ("+", "-", "~", "-/+", "<=")})
    print("  open cidr 22:", check_cidr_open(["0.0.0.0/0"], port=22))
    print("  pinned '~> 5.0':", check_pinned("~> 5.0"),
          "| pinned 'latest':", check_pinned("latest"))

    print("== 2. VPC / cluster checks (prod) ==")
    print("  usable IPs /19:", usable_ips("10.10.0.0/19"),
          "| /24:", usable_ips("10.10.96.0/24"))
    vpc = check_vpc_layout("10.10.0.0/16",
                           ["10.10.0.0/19", "10.10.32.0/19", "10.10.64.0/19"],
                           ["10.10.96.0/24", "10.10.97.0/24", "10.10.98.0/24"],
                           "prod")
    print("  good VPC findings:", vpc)
    print("  small private subnet:",
          check_vpc_layout("10.10.0.0/16", ["10.10.0.0/24"], ["10.10.96.0/24"], "prod"))
    print("  endpoint 0.0.0.0/0 prod:",
          check_cluster_endpoint(True, ["0.0.0.0/0"], True, "prod"))
    print("  NAT prod single:", check_nat("prod", nat_per_az=False, single_nat=True))
    print("  node group prod min 1:",
          check_node_group({"name": "general", "min_size": 1, "max_size": 3,
                            "capacity_type": "ON_DEMAND"}, "prod"))

    print("== 3. IAM verification ==")
    good_policy = {"Version": "2012-10-17", "Statement": [{
        "Effect": "Allow",
        "Action": ["s3:GetObject", "s3:PutObject"],
        "Resource": "arn:aws:s3:::orders-invoices-prod/*"}]}
    bad_policy = {"Version": "2012-10-17", "Statement": [{
        "Effect": "Allow", "Action": ["s3:*"], "Resource": "*"}]}
    print("  good policy findings:", verify_iam_policy(good_policy))
    print("  bad policy findings:", verify_iam_policy(bad_policy))
    print("  trust match orders/orders-api:",
          verify_trust_matches("system:serviceaccount:orders:orders-api",
                               "orders", "orders-api"))
    print("  trust mismatch (typo):",
          verify_trust_matches("system:serviceaccount:order:orders-api",
                               "orders", "orders-api"))
    print("  node role extra policy:",
          verify_node_role(["AmazonEKSWorkerNodePolicy", "AmazonS3FullAccess"]))

    print("== 4. rolling update (3 replicas, surge 1, unavailable 1, PDB 2) ==")
    steps, ok = simulate_rolling_update(3, max_surge=1, max_unavailable=1,
                                        pdb_min_available=2)
    for old, new, avail in steps:
        print("   old=%d new=%d available=%d" % (old, new, avail))
    print("  PDB respected:", ok)

    print("checks passed")


def _self_test():
    # plan symbols
    assert classify_plan_change("+") == "create"
    assert classify_plan_change("-/+") == "replace"
    try:
        classify_plan_change("?")
        raise AssertionError("unknown symbol accepted")
    except ValueError:
        pass
    # critical replacement is an error; empty plan is clean
    f = validate_plan([{"address": "aws_db_instance.main",
                        "type": "aws_db_instance", "action": "-/+"}])
    assert len(f) == 1 and f[0]["level"] == "error"
    assert validate_plan([]) == []
    # CIDR math: AWS reserves 5
    assert usable_ips("10.10.0.0/19") == 8192 - 5
    assert usable_ips("10.10.96.0/24") == 256 - 5
    # pinning
    assert check_pinned("~> 20.0") and check_pinned("1.13.0")
    assert not check_pinned("latest") and not check_pinned("")
    # VPC: /24 private subnet is an error; good layout is clean
    assert check_vpc_layout("10.10.0.0/16", ["10.10.0.0/19", "10.10.32.0/19",
                                             "10.10.64.0/19"],
                            ["10.10.96.0/24"], "prod") == []
    assert any(x["level"] == "error" for x in
               check_vpc_layout("10.10.0.0/16", ["10.10.0.0/24"],
                                ["10.10.96.0/24"], "prod"))
    # endpoint + NAT
    assert check_cluster_endpoint(True, ["203.0.113.10/32"], True, "prod") == []
    assert check_cluster_endpoint(True, ["0.0.0.0/0"], True, "prod")
    assert check_nat("prod", False, True)
    assert check_nat("dev", False, True) == []
    # node groups
    assert check_node_group({"name": "g", "min_size": 3, "max_size": 6,
                             "capacity_type": "ON_DEMAND"}, "prod") == []
    assert check_node_group({"name": "g", "min_size": 1, "max_size": 3,
                             "capacity_type": "ON_DEMAND"}, "prod")
    # IAM
    assert verify_iam_policy({"Statement": [{"Effect": "Allow",
        "Action": ["s3:GetObject"], "Resource": "arn:aws:s3:::b/*"}]}) == []
    assert verify_iam_policy({"Statement": [{"Effect": "Allow",
        "Action": "*", "Resource": "*"}]})
    assert verify_trust_matches("system:serviceaccount:orders:orders-api",
                                "orders", "orders-api")
    assert not verify_trust_matches("system:serviceaccount:orders:other",
                                    "orders", "orders-api")
    assert verify_node_role(list(NODE_ROLE_ALLOWED)) == []
    assert verify_node_role(["AmazonS3FullAccess"])
    # rollout: PDB 2 with 3 replicas, surge 1 / unavailable 1 stays safe
    steps, ok = simulate_rolling_update(3, 1, 1, 2)
    assert ok and steps[-1] == (0, 3, 3)
    # rollout with max_unavailable 3 and PDB 2 must violate the PDB
    _, ok2 = simulate_rolling_update(3, 1, 3, 2)
    assert not ok2


if __name__ == "__main__":
    _self_test()
    main()
