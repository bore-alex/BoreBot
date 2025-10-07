import json
import pywikibot
import yaml


wikidata_site = pywikibot.Site('wikidata', 'wikidata')
site = pywikibot.Site('commons', 'commons')
repo = site.data_repository()
site.login()


with open('config.yaml', 'r', encoding='utf-8') as cfg_f:
    cfg = yaml.safe_load(cfg_f)

file_path = cfg.get('file_path')
camera_qid = cfg.get('camera_qid')

if not file_path or not camera_qid:
    raise ValueError("'file_path' or 'camera_qid' are missing in config.yaml")

CAPTURED_WITH_PROPERTY = 'P4082'
data = []

with open(file_path, 'r', encoding='utf-8') as f:
    for line in f:
        data.append(json.loads(line))

for item_data in data:
    img_name = item_data.get('img_name')
    if img_name:
        page = pywikibot.FilePage(site, img_name)
        item = page.data_item()
        value_id = pywikibot.ItemPage(repo, camera_qid)
        property_id = CAPTURED_WITH_PROPERTY

        # checking if statement already exist
        existing_claims = item.claims.get(property_id, [])
        if any(claim.target == value_id for claim in existing_claims):
            print(f'"captured with" already exists for {img_name}')
        else:
            new_claim = pywikibot.Claim(wikidata_site, property_id)
            new_claim.setTarget(value_id)
            item.addClaim(new_claim, bot=True, tags='BotSDC')
            print(f'"captured with" added for {img_name}')
    else:
        print('img_name not found in item_data')
