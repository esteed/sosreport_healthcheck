##
# Copyright (c) 2000-2007,2011, 2022 SIOS Technology Corp.
##
# James Bottomley 7 October 1997
##
######################## LifeKeeper Solaris CHANGE LOG #######################
#
# MR		date	user	description
# ==		====	====	==========
# lksol990001	01Feb99	jejb	add cascading failover for NFS and SWS
# lksol990072	13May99	jejb	Enhancements to support VM RKs
# lksol990163	06Dec99	jejb	changes for Code Inspection 3603
#
####################### LifeKeeper Linux CHANGE LOG ##########################
#
# MR            date      user    description  
# ==            ====      ====    ===========
# lklin000981   19Jul00   clemep  add usage message
# lklin00000397 13Sep00   clemep  filesystem health monitoring
# lklin00002072 22Feb02   lcg     Allow semicolon to terminate key=value 
# lklin00003846 04Apr06   PRC     add devnum and devcmp subroutines
# lklin00003843 10Aug06   cew     add process flag handling
# lklin00004224 29Mar07   cew     handle special characters in uuid
# lklin00004908 18Sep08   PRC     log to STDERR, not STDOUT
# bug1555	08Feb11   cew     get realdev() before stat()
########################## end CHANGE LOG ####################################
##
# LifeKeeper bootstrap module for perl
#
# EXPORTS:
#	LKlog LIST;
#
# NOTE NOTE NOTE
#
# INC paths are usually evaluated at compile time so you must require this
# module surrounded by BEGIN { }
##

use Cwd;

sub LKlog {
	# a search of the source tree does not reveal any users of this
	# interface, so don't bother trying to map it onto a new API.
	print STDERR "Deprecated interface 'LKlog' called by $0\n";
}

##
# the following two routines are used for adding and retrieving keyed
# options to the resource info field.  They will mainly be used by
# resources with dependencies which wish to record information in the
# info fields of their children (specifically volume managers).
##
sub getkey {
	my($str, $key, $sep, $ret);
	($str, $key, $sep) = @_;
	$sep="\002" if (!defined($sep));
	$ret = '';
	foreach $_ (split /$sep/, $str) {
		($ret) = (/^$key=(.*)$/);
		last if ($ret ne '');
	}
	return $ret;
}

sub setkey {
	my($str, $key, $value, $sep, $ret);
	($str, $key, $value, $sep) = @_;
	$sep="\002" if (!defined($sep));
	@ret = ();
	$found = 0;
	foreach $_ (split /$sep/, $str, -1) {
		if(/^$key=/) {
			$found = 1;
			# a null $value eliminates the key
			push @ret, "$key=$value" if ($value ne '');
		}
		else {
			push @ret, $_;
		}
    }
	push(@ret, "$key=$value") if ($found == 0 && $value ne '');
	return join($sep, @ret);
}

# process LifeKeeper options and generic ones

sub lcdprocessopts {
	require 'getopts.pl';
	return Getopts('GD:ZQ'.$_[0]);
}

# return the resource instance information for "tag"

sub getResourceInfo { # params: tag
	my $tag = shift;
	@_=LK::ins_list('', '', '', '', $tag, '');
	return split /\001/, $_[0];
}

# get the "field"th resource field from "tag"

sub getResourceField { # params: tag field (field is 1 to 14)
	my $tag = shift;
	my $field = shift;
	@_ = getResourceInfo($tag);
	return $_[$field-1]; # return the "field"th field
}

# find the first child resource of "tag" that is of application type "childapp" 
# and optionally of resource type "childres"
#
# return the child's resource tag name
# normally used with a filesys resource to get its underlying scsi device

sub getChildTag { # params: tag childapp [childres]
	my $tag = shift;
	my $childapp = shift;
	my $childres = shift;

	# find "tag"'s child resources of type app/res
	$_ = LK::dep_list('', $tag, '', $childapp, $childres, '') || return '';
	# return the tag name of the first child resource
	return (split /\001/, (split /\n/)[0])[1];
}

# return device major/minor
sub devnum { # params: device_name
	my $dev = Cwd::realpath(shift);
	return (stat($dev))[6];
}

# compare two devices by major/minor
sub devcmp { # params: device_1 device_2
	return devnum(shift) <=> devnum(shift);
}

# resolve a hostname.
# if the hostname is ip, do nothing. else if resolving failed, return undef.
sub resolve_hostname { # param: hostname
	my $hostname = shift;
	if ($hostname !~ m/^(\d+)\.(\d+)\.(\d+)\.(\d+)$/) {
		my $addrs = gethostbyname($hostname);
		return undef unless defined $addrs; # resolve failed
		$hostname = join('.', unpack('C4', $addrs));
	}
	return $hostname;
}

# resolve the hostname of a NAS device (format: <host>:<export point>).
sub resolve_nas { # param: nas_device
	(my $nas_host, my $nas_export) = split ':', shift;
	$nas_host = resolve_hostname($nas_host);
	if (defined $nas_host) {
		return join ':', ($nas_host, $nas_export);
	}else{
		return undef;
	}
}

# check equality of NAS devices (format: <host>:<export point>) by hostname-resolved string.
# if either device is not NAS or resolving failed, return "" (false).
# otherwise, return 1 (true) when equal.
sub naseq { # params: nas_device1 nas_device2
	(my $dev1 = shift) =~ s@/$@@;
	(my $dev2 = shift) =~ s@/$@@;
	return "" unless ($dev1 =~ /^\w.*:/ && $dev2 =~ /^\w.*:/);
	$dev1 = resolve_nas($dev1);
	$dev2 = resolve_nas($dev2);
	return "" unless (defined $dev1 && defined $dev2);
	return $dev1 eq $dev2;
}

# return 0 if flag exists
sub test_flag { # params: flag tag
	my $flag=shift;
	my $tag=shift;
	$tag=~s|/|.|g;	# convert '/' to '.' for use in filename

	return LK::flg_test('', "!volatile!gen_${flag}_${tag}");
}

sub create_flag { # params: flag tag
	my $flag=shift;
	my $tag=shift;
	$tag=~s|/|.|g;	# convert '/' to '.' for use in filename

	return LK::flg_create('', "!volatile!gen_${flag}_${tag}");
}

# return 0 if flag existed
sub remove_flag { # params: flag tag
	my $flag=shift;
	my $tag=shift;
	$tag=~s|/|.|g;	# convert '/' to '.' for use in filename

	my $check=test_flag($flag,$tag);
	LK::flg_remove('', "!volatile!gen_${flag}_${tag}") if ($check==0);
	return $check;
}

# return 1 on success, 0 otherwise
sub create_processPID { # params: name tag pid
	my $name=shift;
	my $tag=shift;
	my $pid=shift;
	$tag=~s|/|.|g;	# convert '/' to '.' for use in filename
	open (PID, ">/var/LifeKeeper/${name}_${tag}") || return 0;
	print PID "$pid";
	close(PID);
	return 1;
}

# return pid of process if running, 0 otherwise
sub check_processPID { # params: name tag uuid
	my $name=shift;
	my $tag=shift;
	my $uuid=shift;
	$tag=~s|/|.|g;	# convert '/' to '.' for use in filename

	# make sure daemon is running
	if (open (PID, "/var/LifeKeeper/${name}_${tag}")) {
		my $pid = <PID>;
		close(PID);
		if (open(PID, "/proc/$pid/cmdline")) {
			my $cmdline = <PID>;
			close(PID);
			# verify this process is the correct process
			if ($cmdline=~m|$name.*$tag.*\Q$uuid\E|) {
				return $pid;
			}
		}
		remove_processPID($tag);
	}
	return 0;
}

sub remove_processPID { # params: name tag 
	my $name=shift;
	my $tag=shift;
	$tag=~s|/|.|g;	# convert '/' to '.' for use in filename

	system ("rm -rf /var/LifeKeeper/${name}_${tag}");
}

sub terminate_processPID { # params: tag pid
	my $tag=shift;
	my $pid=shift;
	$tag=~s|/|.|g;	# convert '/' to '.' for use in filename

	kill 'HUP', $pid if ($pid);
	remove_processPID($tag);
}

# read in the defaultfile

if (!defined($LK_READ_DEFAULT_FILE)) {

	$defaultfile = '/etc/default/LifeKeeper';
    
	open(DEFAULTFILE, $defaultfile) || die 
	"Can't open default file ".$defaultfile;
    
	DEFAULTLINE: while(<DEFAULTFILE>) {
		# ignore comment lines and lines which don't have an `=' in
		next DEFAULTLINE if (/^[ 	]*\#/ || !/=/);
      
		# lklin00002072 semicolon can terminate value
		@i = split /[= 	;]/;
		chomp $i[1];
		$ENV{$i[0]} = $i[1];
	}
}

$LK_READ_DEFAULT_FILE=1;

##
# now set up the standard include path.
##

@INC = ("$ENV{'LKROOT'}/lib64/perl", @INC);

# return true value

1;
