# ldap

A client for directories such as OpenLDAP and Active Directory for Foundation programs, after RFC 4511.

- `At` makes a `Config` for a server that changes to TLS on port 389, `SecureAt` for one with TLS from
  the start on port 636, and `PlainAt` for one without. `User` and `Password` tell who logs in.
- `Open` connects and logs in. To check the password of somebody, open a session as them.
- `Search` takes a `Query` from `Below` or `Only` and returns the entries. They come in pages, so the
  limits of the server do not cut the list.
- `Do` makes a change: `Adding`, `Changing`, `Deleting`, `Renaming` and `SettingPassword`. `Compare`
  asks whether an entry has a value.
- `Escape` makes a value safe for a filter, and `EscapeName` for the name of an entry. Use them for
  every word that comes from outside.
- A `Refusal` of the server does not end the session. An `Error` does.

A user without a password is refused before anything is sent, since servers let such ones in as nobody.
References to other servers are not followed, and the only login is the one with name and password.

## Use

```
dependency ldap ^0.1.0 registry foundation
```

```foundation
import ldap

task count($name String) usize {
    var config = ldap.At("ldap.example.org")
    config.User = "cn=reader,dc=example,dc=org"
    config.Password = "secret"
    const opening = ldap.Open($config)
    const opened = $opening.wait()
    const session = opened else {
        return 0
    }
    const filter = "(cn=" + ldap.Escape(name) + ")"
    const searching = session.Search($ldap.Below("dc=example,dc=org", filter))
    const searched = $searching.wait()
    const found = searched else {
        return 0
    }
    found.Entries.Len()
}
```

The package needs OpenSSL on Linux. `gen/main.py` writes the filters of the tests with ldap3, and the
first ones are the examples of RFC 4515.

## License

MIT OR Apache-2.0.
