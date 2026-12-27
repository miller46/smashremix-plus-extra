"""Local variants of the R52 close-range contacts, in the same impact group."""
from source import BASE, PKG, NAME
from scripts.contact_r52.strikes import hitboxes


def normals():
    for item in ('attacks','combat','grabs','dash'):
        file=item+'_data.asm'
        s=(BASE/'rules'/file).read_text().replace('Humanoid',NAME).replace('HUMANOID',NAME.upper())
        s=hitboxes('Core',file,s)
        # The pointed boots continue past the ankle. Extend just the two sweeps.
        if item in ('attacks','combat'):
            label='    dtilt:' if item=='attacks' else '    dsmash:'
            a,b=s.split(label)
            b=b.replace('28,-2,-2,88,','44,-2,-2,101,').replace('28,-2,5,88,','44,-2,5,101,')
            s=a+label+b
        # One leading foot and one inside shin. Slightly larger boot contacts
        # in air match the wide, pointed N64 shoes.
        if item=='combat':
            a,b=s.split('    nair:')
            b=b.replace('28,-2,-2,55,','43,-2,-2,77,').replace('28,-2,5,55,','43,-2,5,77,')
            b=b.replace('18,-4,4,34,','27,-4,4,66,')
            s=a+'    nair:'+b
        s=s.replace('Actual MK4 forearm/palm','Suit sleeve and blue glove')
        (PKG/file).write_text(s,encoding='utf8',newline='\n')
