#!/usr/bin/env python3
"""Worked example: C1 context and C2 containers for Pantry, a fictional online grocery system.

    python3 example_build.py OUT_DIR    # lints, then writes OUT_DIR/architecture.drawio
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / 'scripts'))
from drawio_kit import Page, write  # noqa: E402

out = Path(sys.argv[1] if len(sys.argv) > 1 else 'out')
TEAM = '#EDF3FB'

c1 = Page('c1', 'C1 System context', 'Pantry: system context', 'Current implementation, example data')
c1.node('shopper', 60, 440, 300, 200, 'Shopper', 'Web or phone', 'user')
c1.boundary('sys', 'Pantry system', 600, 300, 640, 480)
c1.node('pantry', 700, 440, 440, 200, 'Pantry', 'Online grocery ordering', 'app', fill=TEAM)
c1.node('pay', 1440, 300, 300, 200, 'Payment provider', 'Card payments', 'app')
c1.node('mail', 1440, 580, 300, 200, 'Email service', 'Order emails', 'app')
c1.edge('e1', 'shopper', 'pantry', [(360, 540), (700, 540)], 'Orders · HTTPS', (480, 510))
c1.edge('e2', 'pantry', 'pay', [(1140, 470), (1440, 470)], 'Charges cards · HTTPS', (1340, 440))
c1.edge('e3', 'pantry', 'mail', [(1140, 620), (1440, 620)], 'Sends emails · SMTP', (1340, 650))
c1.footer('Example only. Every box and arrow in a real diagram must trace to code, a design decision, or deployment evidence.',
          'Legend: blue = owned by the team, white = external. Solid = exists.')

c2 = Page('c2', 'C2 Containers', 'Pantry: containers', 'Current implementation, example data')
c2.node('shopper', 20, 300, 240, 200, 'Shopper', '', 'user')
c2.boundary('sys', 'Pantry system', 420, 200, 900, 740)
c2.node('web', 500, 300, 300, 200, 'Web app', 'React SPA', 'browser', fill=TEAM)
c2.node('api', 980, 300, 300, 200, 'API', 'Node.js', 'app', fill=TEAM)
c2.node('worker', 500, 640, 300, 200, 'Worker', 'Order jobs', 'app', fill=TEAM)
c2.node('db', 980, 640, 300, 200, 'Database', 'PostgreSQL', 'database', fill=TEAM)
c2.node('pay', 1500, 300, 260, 200, 'Payment provider', '', 'app')
c2.node('mail', 1500, 640, 260, 200, 'Email service', '', 'app')
c2.edge('e1', 'shopper', 'web', [(260, 400), (500, 400)], 'Uses · HTTPS', (340, 370))
c2.edge('e2', 'web', 'api', [(800, 400), (980, 400)], 'Calls · JSON/HTTPS', (890, 370))
c2.edge('e3', 'api', 'db', [(1130, 500), (1130, 640)], 'Reads, writes · SQL', (1220, 570))
c2.edge('e4', 'api', 'pay', [(1280, 400), (1500, 400)], 'Charges · HTTPS', (1410, 370))
c2.edge('e5', 'worker', 'db', [(800, 740), (980, 740)], 'Reads orders · SQL', (890, 710))
c2.edge('e6', 'worker', 'mail', [(650, 840), (650, 900), (1630, 900), (1630, 840)], 'Sends emails · SMTP', (1160, 880))
c2.footer('Example only. The worker polls the database for paid orders; a real diagram states how that was verified.',
          'Legend: blue = owned by the team, white = external. Solid = exists.')

write([c1, c2], out / 'architecture.drawio')
