#!/usr/bin/env bash
# Every Clue Counts - receipt slogan = Target, store # 1375 from the Rec#.
# Target's store locator resolves the number straight to the branch/address.
curl -sL 'https://www.target.com/sl/-/1375' | grep -i -o 'Nicollet Mall[^<"]*' | head
# -> Target Mpls Nicollet Mall Store, 900 Nicollet Mall, Minneapolis, MN
# flag: Shaastra{900_NICOLLET_MALL}
