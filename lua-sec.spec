%global luaver %(lua -e 'print(_VERSION)' | cut -d ' ' -f 2)
%global lualibdir %{_libdir}/lua/%{luaver}
%global luapkgdir %{_datadir}/lua/%{luaver}

Name:		lua-sec
Version:	1.3.2
Release:	1
Summary:	OpenSSL binding for Lua
License:	MIT
Group:		Development/Other
URL:		https://github.com/lunarmodules/luasec
Source0:	https://github.com/lunarmodules/luasec/archive/refs/tags/v%{version}.tar.gz#/luasec-%{version}.tar.gz

BuildRequires:	make
BuildRequires:	lua-devel
BuildRequires:	lua
BuildRequires:	lua-socket
BuildRequires:	pkgconfig(libssl)
Requires:	lua
Requires:	lua-socket

%description
LuaSec is a binding to OpenSSL. It takes a TCP socket from LuaSocket
and starts a TLS session on it. The small static copy of LuaSocket's
buffer and I/O helpers is part of this module: those symbols are not
exported by the system socket module.

%prep
%autosetup -n luasec-%{version}
# The linux target overwrites CFLAGS with -O2 and never uses RPM_OPT_FLAGS,
# so the objects have no debug info and the debugsource package is empty.
sed -i \
	-e 's|^LNX_CFLAGS=.*|LNX_CFLAGS=%{optflags} -fPIC $(INCDIR) $(DEFS)|' \
	-e 's|^LNX_LDFLAGS=.*|LNX_LDFLAGS=%{build_ldflags} -shared $(LIBDIR)|' \
	src/Makefile

%build
# Command-line LIBS replaces the makefile assignment. --no-undefined
# needs liblua on that line; the bundled socket archive references it.
%make_build linux \
	CC=%{__cc} \
	INC_PATH="-I%{_includedir}" \
	LIB_PATH="-L%{_libdir}" \
	LIBS="-lssl -lcrypto -lluasocket -llua -lm" \
	LUAPATH=%{luapkgdir} \
	LUACPATH=%{lualibdir}

%install
%make_install \
	LUAPATH=%{luapkgdir} \
	LUACPATH=%{lualibdir}

%check
export LUA_CPATH="%{buildroot}%{lualibdir}/?.so;;"
export LUA_PATH="%{buildroot}%{luapkgdir}/?.lua;%{buildroot}%{luapkgdir}/?/init.lua;;"
lua -e 'require("ssl")'

%files
%doc CHANGELOG LICENSE README.md
%{lualibdir}/ssl.so
%{luapkgdir}/ssl.lua
%{luapkgdir}/ssl
