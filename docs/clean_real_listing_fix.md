# Clean Real Listing Fix

## Problem
The expanded source version showed weak navigation links such as Airdrie and Bonnyville from Avenue Living. These were not Regina property listings and had fake details like 0 bed / 1 bath.

## Fix
The app now:
- filters non-Regina cities such as Airdrie, Bonnyville, Calgary, Edmonton, Saskatoon, etc.
- rejects weak links without real listing details
- does not create fake 0-bedroom cards unless the listing is truly studio/bachelor
- shows marketplace pages only when searching marketplaces/all
- prioritizes proper Regina property/listing records
- keeps source websites configured for discovery, but visible cards must pass strict Regina/detail filters

## Result
Search results should now show proper Regina rental cards such as:
- Avana 1/2/3 bedroom listings
- Broadstreet Regina properties
- Mainstreet Regina apartments
- Avenue Living Regina properties
- Boardwalk Regina properties
