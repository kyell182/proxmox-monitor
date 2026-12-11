import ssl

import certifi

from proxmox.client import build_ssl_context


def test_custom_ca_context_still_verifies_chain_and_host():
    context = build_ssl_context(certifi.where())
    assert context.verify_mode == ssl.CERT_REQUIRED
    assert context.check_hostname
    assert not context.verify_flags & ssl.VERIFY_X509_STRICT
