// Sentinel Support: the technician's profile (name and picture) that the customer sees in the
// "wants to connect" dialog. Stored as local options; read by the Rust client when it logs in to
// the customer (src/client.rs). Without a name, the Windows/Microsoft account's full name is used.
import 'dart:convert';
import 'dart:io';

import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:flutter_hbb/common.dart';
import 'package:flutter_hbb/common/widgets/dialog.dart' show change2fa;
import 'package:flutter_hbb/desktop/pages/desktop_home_page.dart'
    show setPasswordDialog;
import 'package:flutter_hbb/models/platform_model.dart';
import 'package:get/get.dart';
import 'package:image/image.dart' as img;

/// Version shown to people; keep in sync with SENTINEL_VERSION in libs/hbb_common/src/config.rs.
const kSentinelVersion = '1.0.0';
const kSentinelOptDisplayName = 'sentinel-display-name';
const kSentinelOptAvatar = 'sentinel-avatar';
// Secret technician key: our server only lets PCs that send it start a connection.
const kSentinelOptTechKey = 'sentinel-technician-key';

/// Avatars travel inside the login request, which the customer side caps at 128 KiB before
/// authorization, so the picture is cropped to a small square PNG.
const _kAvatarSize = 128;

class SentinelProfileEditor extends StatefulWidget {
  const SentinelProfileEditor({Key? key}) : super(key: key);

  @override
  State<SentinelProfileEditor> createState() => _SentinelProfileEditorState();
}

class _SentinelProfileEditorState extends State<SentinelProfileEditor> {
  final _nameController = TextEditingController();
  final _techKeyController = TextEditingController();
  bool _hasTechKey = false;
  String _avatar = '';
  String _status = '';

  @override
  void initState() {
    super.initState();
    _nameController.text =
        bind.mainGetLocalOption(key: kSentinelOptDisplayName).trim();
    _avatar = bind.mainGetLocalOption(key: kSentinelOptAvatar).trim();
    _hasTechKey =
        bind.mainGetLocalOption(key: kSentinelOptTechKey).trim().isNotEmpty;
  }

  @override
  void dispose() {
    _nameController.dispose();
    _techKeyController.dispose();
    super.dispose();
  }

  Future<void> _saveName() async {
    final name = _nameController.text.trim();
    await bind.mainSetLocalOption(key: kSentinelOptDisplayName, value: name);
    setState(() => _status = name.isEmpty
        ? 'Name cleared: your Windows account name is used.'
        : 'Saved. Customers will see "$name".');
  }

  Future<void> _saveTechKey() async {
    final k = _techKeyController.text.trim();
    await bind.mainSetLocalOption(key: kSentinelOptTechKey, value: k);
    _techKeyController.clear();
    setState(() {
      _hasTechKey = k.isNotEmpty;
      _status = k.isEmpty
          ? 'Technician key removed: this PC can no longer start connections.'
          : 'Technician key saved: this PC may start connections.';
    });
  }

  Future<void> _pickAvatar() async {
    final result = await FilePicker.platform.pickFiles(
      type: FileType.custom,
      allowedExtensions: ['png', 'jpg', 'jpeg', 'bmp', 'gif', 'webp'],
      lockParentWindow: true,
    );
    final path = result?.files.single.path;
    if (path == null) return;
    try {
      final decoded = img.decodeImage(await File(path).readAsBytes());
      if (decoded == null) {
        setState(() => _status = 'That file is not a picture we can read.');
        return;
      }
      final square = img.copyResizeCropSquare(decoded, size: _kAvatarSize);
      final dataUri =
          'data:image/png;base64,${base64Encode(img.encodePng(square))}';
      await bind.mainSetLocalOption(key: kSentinelOptAvatar, value: dataUri);
      setState(() {
        _avatar = dataUri;
        _status = 'Picture saved.';
      });
    } catch (e) {
      setState(() => _status = 'Could not use that picture: $e');
    }
  }

  Future<void> _removeAvatar() async {
    await bind.mainSetLocalOption(key: kSentinelOptAvatar, value: '');
    setState(() {
      _avatar = '';
      _status = 'Picture removed.';
    });
  }

  @override
  Widget build(BuildContext context) {
    final fallback = Container(
      width: 64,
      height: 64,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        border: Border.all(color: MyTheme.accent, width: 1.5),
      ),
      child: Icon(Icons.person, size: 36, color: MyTheme.accent),
    );
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'This is what the customer sees when you ask to connect.',
            style: Theme.of(context).textTheme.bodySmall,
          ),
          const SizedBox(height: 12),
          Row(
            crossAxisAlignment: CrossAxisAlignment.center,
            children: [
              buildAvatarWidget(avatar: _avatar, size: 64, fallback: fallback) ??
                  fallback,
              const SizedBox(width: 16),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    TextField(
                      controller: _nameController,
                      maxLength: 40,
                      decoration: const InputDecoration(
                        hintText: 'Your name (empty = Windows account name)',
                        counterText: '',
                      ),
                      onSubmitted: (_) => _saveName(),
                    ),
                    const SizedBox(height: 8),
                    Wrap(
                      spacing: 8,
                      runSpacing: 8,
                      children: [
                        ElevatedButton(
                            onPressed: _saveName,
                            child: const Text('Save name')),
                        OutlinedButton(
                            onPressed: _pickAvatar,
                            child: const Text('Choose picture')),
                        if (_avatar.isNotEmpty)
                          OutlinedButton(
                              onPressed: _removeAvatar,
                              child: const Text('Remove picture')),
                      ],
                    ),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          Text(
            _hasTechKey
                ? 'Technician key: set. This PC may start connections.'
                : 'Technician key: not set. Only technicians need one; customers do not.',
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
                color: _hasTechKey ? MyTheme.sentinelMint : null),
          ),
          const SizedBox(height: 8),
          Row(
            children: [
              Expanded(
                child: TextField(
                  controller: _techKeyController,
                  obscureText: true,
                  enableSuggestions: false,
                  autocorrect: false,
                  decoration: InputDecoration(
                    hintText: _hasTechKey
                        ? 'Paste a new key to replace it'
                        : 'Paste your technician key',
                  ),
                  onSubmitted: (_) => _saveTechKey(),
                ),
              ),
              const SizedBox(width: 8),
              ElevatedButton(
                  onPressed: _saveTechKey, child: const Text('Save key')),
            ],
          ),
          if (_status.isNotEmpty)
            Text(_status, style: Theme.of(context).textTheme.bodySmall)
                .marginOnly(top: 8),
        ],
      ),
    );
  }
}


// ---------------------------------------------------------------------------------------------
// Unattended access (customer side). Off by default: every session needs the customer's click.
// It can only be switched on at the customer's own PC, when Sentinel Support is installed and
// after at least one session the customer accepted. It needs a strong permanent password AND a
// phone code (2FA); the server-side switch (libs/hbb_common/src/config.rs,
// sentinel_unattended_override) ignores it without 2FA.
const kSentinelOptUnattended = 'sentinel-unattended';
const kSentinelOptHadSession = 'sentinel-had-session';

class SentinelUnattendedEditor extends StatefulWidget {
  const SentinelUnattendedEditor({Key? key}) : super(key: key);

  @override
  State<SentinelUnattendedEditor> createState() =>
      _SentinelUnattendedEditorState();
}

class _SentinelUnattendedEditorState extends State<SentinelUnattendedEditor> {
  bool _installed = false;
  bool _hadSession = false;
  bool _passwordSet = false;
  bool _has2fa = false;
  bool _on = false;

  @override
  void initState() {
    super.initState();
    _refresh();
  }

  Future<void> _refresh() async {
    final installed = bind.mainIsInstalled();
    final had =
        (await bind.mainGetOption(key: kSentinelOptHadSession)).isNotEmpty;
    final pw =
        (await bind.mainGetCommon(key: 'permanent-password-set')) == 'true';
    final tfa = bind.mainHasValid2FaSync();
    final on = (await bind.mainGetOption(key: kSentinelOptUnattended)) == 'Y';
    if (!mounted) return;
    setState(() {
      _installed = installed;
      _hadSession = had;
      _passwordSet = pw;
      _has2fa = tfa;
      _on = on;
    });
  }

  Future<void> _setOn(bool on) async {
    await bind.mainSetOption(
        key: kSentinelOptUnattended, value: on ? 'Y' : 'N');
    await _refresh();
  }

  Widget _step(bool done, String text, String button, VoidCallback onTap) {
    return Row(
      children: [
        Icon(done ? Icons.check_circle : Icons.radio_button_unchecked,
            size: 18, color: done ? MyTheme.sentinelMint : null),
        const SizedBox(width: 8),
        Expanded(child: Text(text)),
        OutlinedButton(onPressed: onTap, child: Text(button)),
      ],
    ).marginOnly(bottom: 8);
  }

  @override
  Widget build(BuildContext context) {
    final small = Theme.of(context).textTheme.bodySmall;
    final children = <Widget>[
      Text(
        'Lets your technician connect without anyone at this PC clicking Accept. '
        'Needs a strong password and a code from the technician\'s phone. '
        'Leave it off unless you have agreed on it with your technician.',
        style: small,
      ).marginOnly(bottom: 12),
    ];
    if (!_installed) {
      children.add(Text('Install Sentinel Support on this PC first.',
          style: small));
    } else if (!_hadSession) {
      children.add(Text(
          'Available after the first session that was accepted on this PC.',
          style: small));
    } else {
      children.addAll([
        _step(_passwordSet, 'Strong password (12+ characters)',
            _passwordSet ? 'Change' : 'Set',
            () => setPasswordDialog(notEmptyCallback: _refresh)),
        _step(_has2fa, 'Code from the technician\'s phone (2FA)',
            _has2fa ? 'Remove' : 'Set up', () => change2fa(callback: _refresh)),
        Row(
          children: [
            Switch(
              value: _on && _has2fa,
              onChanged: (_passwordSet && _has2fa) || _on ? _setOn : null,
            ),
            const SizedBox(width: 8),
            Expanded(
              child: Text(
                _on && _has2fa
                    ? 'Unattended access is ON. Every connection still shows on this screen.'
                    : 'Unattended access is off. Every session needs a click on Accept.',
                style: TextStyle(
                    color: _on && _has2fa ? MyTheme.sentinelMint : null),
              ),
            ),
          ],
        ),
      ]);
    }
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 12),
      child: Column(
          crossAxisAlignment: CrossAxisAlignment.start, children: children),
    );
  }
}
