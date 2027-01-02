import os

import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ["MOLECULE_INVENTORY_FILE"]).get_hosts("all")


def test_hosts_file(host):
    f = host.file("/etc/hosts")

    assert f.exists
    assert f.user == "root"
    assert f.group == "root"


def test_wireguard_installed(host):
    assert host.package("wireguard-tools").is_installed


def test_wireguard_layout(host):
    assert host.file("/etc/wireguard/wg0.conf").exists
    assert host.file("/etc/wireguard/server.private").exists
    assert host.file("/usr/bin/wg").exists
