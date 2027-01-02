sa-vpn-wireguard
================

[![Build Status](https://github.com/softasap/sa-vpn-wireguard/workflows/CI/badge.svg?event=push)](https://github.com/softasap/sa-vpn-wireguard/actions?query=workflow%3ACI)

Installs a [WireGuard](https://www.wireguard.com/) VPN server: `wireguard`
from the distro repositories (in-tree kernel module on every supported
platform — no DKMS, no COPR, no reboots), server keys, a `wg0` config via
`wg-quick@wg0` (systemd) / `wg-quick.wg0` (openrc), per-user peers with
generated client profiles pulled back to the controller.

Supported platforms: Ubuntu (jammy, noble), Debian (bookworm, trixie),
Rocky Linux 9 (wireguard-tools from EPEL 9, kernel 5.14 in-tree),
Alpine 3.19+ (wireguard-tools-wg-quick from community, openrc).

Simple

```YAML
  roles:
    - {
        role: "sa-vpn-wireguard"
      }
```

Advanced:

```YAML

  vars:
    - root_dir: ..

    - my_vpn_users:
      - {
        name: slavko,
        client_peer_address: "192.168.44.30/32"
        }
      - {
        name: openhabian
        }


  roles:
    - {
        role: "sa-vpn-wireguard",
        wg_firewall: none, # none (default; MASQUERADE via wg0 PostUp) | ufw | iptables
        wg_vpn_dns_list: "8.8.8.8",
        wg_vpn_network_prefix: "192.168.44",
        wg_vpn_network_client_start: 30,
#        wg_vpn_external_address: "{{ box_address | default(wg_external_address_guessed) }}"
        wg_vpn_port: 51820,
        wg_users: "{{ my_vpn_users }}"
      }
```

Role variables (defaults, see `defaults/main.yml`):

| Variable | Default | Purpose |
|----------|---------|---------|
| `wg_firewall` | `none` | `none` (MASQUERADE via wg0 PostUp/PostDown) \| `iptables` \| `ufw` |
| `wg_vpn_dns_list` | `8.8.8.8` | DNS handed to clients |
| `wg_vpn_network_prefix` | `192.168.44` | tunnel subnet prefix |
| `wg_vpn_network` | `192.168.44.1/24` | server tunnel address |
| `wg_vpn_network_client_start` | `30` | first auto-assigned client address |
| `wg_vpn_external_address` | guessed (`ansible_default_ipv4`) | public endpoint address in client profiles |
| `wg_vpn_port` | `51820` | UDP listen port |
| `wg_users` | `[]` | peers to register; optional `client_peer_address` pin |
| `wg_out_dir` | `/etc/wireguard/out` | generated client profiles (pulled to the controller) |
| `wg_peer_dir` | `/etc/wireguard/conf.d` | server-side peer config snippets |

Generated artifacts: per-user client profiles land in `/etc/wireguard/out/<user>.conf`
(mode 0600 — they carry the client private key) and are pulled to the controller's
`playbook_dir/generated`. `wg_add_peer.sh` and `wg_recompile_config.sh` remain available
for manual peer management; `wg0.conf.dist` keeps the pristine templated config
(`wg0.conf` itself uses `SaveConfig = true`, so live peers persist into it).

Migration notes (from the legacy dkms/PPA era)
----------------------------------------------

The kernel module is in-tree everywhere we support (kernel >= 5.6): the
legacy `wireguard-dkms` + COPR/unstable-repo + reboot dance is gone, along
with the `option_allow_unstable_on_debian` toggle and the centos/7 copr
repo. `wg0.conf` is now templated once (first provision only) — afterwards
`SaveConfig` owns the file; config template changes flow through the
restart handler. Client and peer config files are written 0600 (the legacy
role wrote them world-readable).

## Using mobile clients

So far, one of mobile clients we are aware of is not yet officially released   https://play.google.com/store/apps/details?id=com.wireguard.android

If you want to pass configuration to mobile you can use https://github.com/fukuchi/libqrencode (accessible via apt in debian flavour)

Than your command might look like

```sh
  ./wg_add_peer.sh > out
  # edit out if needed
  cat out | qrencode -t ANSIUTF8
  # scan with phone
█████████████████████████████████████████████████████████████████████
█████████████████████████████████████████████████████████████████████
████ ▄▄▄▄▄ █ ▀▄███▄▀███▀ █▀▄█▄▀█▀██  █ ██▀ ▄██▄▄█▀▀█  █  █ ▄▄▄▄▄ ████
████ █   █ █  ▄ █▀▄ ▄ █▄  █▀ █▄▀▄▀▄▀▄ ▄ ▄▄   ▀▄▀▄█  ▀▄ ▄ █ █   █ ████
████ █▄▄▄█ █▀▀█▄█ ▄▀█▀█▀▄▀█▄  ▀█ ▄▄▄ █▄ █ █ ██▀▀█▄▄▀█▀ ▄██ █▄▄▄█ ████
████▄▄▄▄▄▄▄█▄▀ ▀▄█▄▀▄▀ ▀▄█▄█ ▀▄▀ █▄█ ▀▄▀ █ ▀ ▀▄█ █▄▀ █▄▀▄█▄▄▄▄▄▄▄████
████ ▄█▀▄▄▄█▀ ▀▄█▀▀██▄▀▀ █▀██▄ ▄  ▄   ██▀▄▄▄▀▀█▄▄█▀  █ █ ▀▀ █▄ ▄ ████
█████▄▀▀▄▄▄██▀▄  █ █▀  ▄██▄▄ ▀▄▄▄██▄ ▄▀▀▄▀▄▀ ▀▀█▀▄▀ ▄█ ▄▄  ▄█ ██▀████
████ █▄█▀ ▄█ ▀▀▀█  ▀█▄▄▄ ███ ▀ ▀ █▀▀█████▀▀█▀█▀████▀▄ ▄▀█ ▄ ▄▀ ██████
██████ █ ▀▄  ██▄▄▄ ▄█▄▄▄█▄    ▄ ▀▀██  ▄ █▄▀ ▀▄██▄▄▄▀▀▀▀▀ ▄▄▄█▀▄▄ ████
████▀▀██▀█▄ ▀ ▄ ▀▀▀▀▀██ ▄▀█▄  ▀ ▄▄▄▀▀▄▀ ▄ ▀▄▄▄▀█▀▄█▀▄▄▀▀██▀▄▄▀█▄▄████
██████▄▀▄█▄ █▄▄▀█▄█▄██▄▀▄▀█▀█ ▄ █▄█▄█    ▀▀▀█ ██▄▄▀ █▀  █▄██    ▄████
█████   ▄▀▄▄▄▀█▄▄ ▄█▀█▀ ▄▄ █▄  █ ██▀▀███▀▄ ▄▀█ █ ▄▄ ▀█▄▀█ ▄▀ █▀██████
████ ██ ▀▀▄▄█ █▄██▄▄▄▄██ ▀▄▀▀▄ ▄▄  ██▄▄▀▄█▀▀ ▄ █▀▄▄▀▄▀█▀  ██ █ ▄▄████
████▄▀ ▀ █▄▄▀ ▀ ▄▀▄█▀▀ ▄▄█▄▀█▀▀▀▀█▄█ █▀██  ▄ ▄▄█▄▄▄█▀▄ ▀█  ▀▄█ ▀▀████
████▄ █▀▀▄▄▀█▄ █  ▄ █▀ ▀ ██▀▀▀ ▀   ▀█▄▀▀▄█▄▀▀█▀▄▄▄▀▀▄█ ▄█  ██ ▀██████
████▄ ▀█ ▄▄▄     █▀▀▄▄  █▄██▀ ▄▄ ▄▄▄ ▄ █▀█  ██▄ ▀▄ █ █▄▀ ▄▄▄ █▀▄ ████
████▀██▄ █▄█ ██▄█ █▄▄▀▄ ▄▀█▀ ▄▀  █▄█ ▄▀ █▀ ▄   █▄ ▀█▀▀▀▄ █▄█ ▀  █████
████▀ █▄▄ ▄ ▄██▀ ▄▀▄██▄ ▀▄▄▀▄▀██ ▄▄  █ ██▄▀███▄▀▀██ ▄▀   ▄ ▄▄▀█▄ ████
████▄▄▄ ▄█▄▀▄▄█▄█▄▀▀ █▄▀▄ ▀▄ ▀▄  ▀ ▀▀▄▄  ▀▀  ▄█▄▄█  ▀▀▀  ▀  █ ▀  ████
████▄█▀█▄█▄▀▀▄ █▀▄▄█ █▀ ▀▄█▀▀ ▄▄▀▄▀█▄▀   ▀▄▄ ▄█▄▄ ▀▀  ▄█  ▄▄▀▀▀██████
████▀▄    ▄▀  █ ▀▄ ▄▄▀ █▀ ██▀▀█▄▄▀▀▀ ▄▄  █▀▀█▀  ▀▄ ▀ ▀█▀   ▀ ▄▀██████
████▄▀▄█▄ ▄▄█▄ ▀██ █ ▄▀▀ ▄▀▀ ▄  ██▄▄▄▄▄█ ▄ ▀█▀  ▀███▀▄ ▀▀▄▄ █  ▀▀████
█████ █▀ █▄▄▀▀▄▀  ██▄▀ ▄█▄▀▀   ▀▄▀▄█ ▄▀▀▄█▀▀█▄ ▄ ▄ ▀ ▄    █▀▀▄█ █████
████ ▄ ▀██▄ ▀█  █▄▄▀██▀▄▀█ ▀▀ ▄▄▀▄▀█▀███  ▀▀ █▄ ███▀█▄▀▀█▀▄█▀▀██▄████
████   ▄▀▀▄▄▀ ▄▄▄▄█ █  ▀ ▄    ▄█▄  ▀▀▄▄ █▀▀ ▀▄ ██ ▄█▀▀ ▀ ▀▀ █▀▀▀▀████
████▄█ █▄ ▄▀▀ ▀▀ ▀ ▀▀▄ ▄█▀█▄  ▄ ▀▄█▄█▀▀▀▀▀ █▄▀▄  ▄      ▀▄▄  ▀█▄▀████
████▀▀ ▄ ▄▄  ▄▀█ ▀▄▄██▄▄▀▄█▀█▄▀▀ ▄██▄ ▀  ▀  ▀ ▄▄██ ▀▀▀  █▀▀▀▄█▄  ████
████▄▄▄▄██▄▄ ██▀▀  ▀ ▄█▄▀███ ▀▄▄ ▄▄▄ ▄█▄ ▀ ███▀█▀▄▄ ▀ ▀▀ ▄▄▄ ▀█▄ ████
████ ▄▄▄▄▄ █▀▄▀ ▄█▀▄█▄█ █ ▀█ ▄ █ █▄█ █ ▀▄▀  ▄▄▀▄█▄ ▀▄██▄ █▄█ ▄  ▀████
████ █   █ █▄█▀██▄ ██▀ ▄▄▄██▀▀▀█ ▄   ██▄█  ▀█▄▀█ ▄ ▄▄▄▀█ ▄  ▄█ █▀████
████ █▄▄▄█ █▀ ▄▀ ▀█ █▀▀▀  ▀▄▄█  █▀▀█▄ ▄▀▄█▄ ▀▄▀ ▀▄▀▀▄▀▄█▀██ ▄▄  █████
████▄▄▄▄▄▄▄█▄▄▄██▄████▄▄▄█▄█▄▄▄█▄███▄▄▄█▄█▄▄████▄▄██▄▄▄▄██▄█▄█▄▄▄████
█████████████████████████████████████████████████████████████████████
█████████████████████████████████████████████████████████████████████
root@wireguard:/etc/wireguard# 


```



## Migration notes

### From 0.5.0

- `option_allow_unstable_on_debian` — removed. WireGuard has been mainline since kernel 5.6 and is packaged in Debian 11+; the unstable-repo fallback is obsolete.

Copyright and license
---------------------

Code is dual licensed under the [BSD 3 clause] (https://opensource.org/licenses/BSD-3-Clause) and the [MIT License] (http://opensource.org/licenses/MIT). Choose the one that suits you best.

Reach us:

Subscribe for roles updates at [FB] (https://www.facebook.com/SoftAsap/)

Join gitter discussion channel at [Gitter](https://gitter.im/softasap)

Discover other roles at  http://www.softasap.com/roles/registry_generated.html

visit our blog at http://www.softasap.com/blog/archive.html
