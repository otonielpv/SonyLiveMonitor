.class public Lcom/sony/scalar/lib/ssdpdevice/ServerConf;
.super Ljava/lang/Object;
.source "ServerConf.java"


# instance fields
.field public descriptionFile:Ljava/lang/String;

.field public descriptionPath:Ljava/lang/String;

.field public deviceDescription:Ljava/lang/String;

.field public retry:I

.field public ssdpPort:I


# direct methods
.method public constructor <init>()V
    .locals 2

    .prologue
    const/4 v1, 0x0

    .line 4
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    .line 6
    iput-object v1, p0, Lcom/sony/scalar/lib/ssdpdevice/ServerConf;->deviceDescription:Ljava/lang/String;

    .line 7
    iput-object v1, p0, Lcom/sony/scalar/lib/ssdpdevice/ServerConf;->descriptionPath:Ljava/lang/String;

    .line 9
    const/4 v0, 0x0

    iput v0, p0, Lcom/sony/scalar/lib/ssdpdevice/ServerConf;->retry:I

    .line 10
    iput-object v1, p0, Lcom/sony/scalar/lib/ssdpdevice/ServerConf;->descriptionFile:Ljava/lang/String;

    .line 11
    const v0, 0xee48

    iput v0, p0, Lcom/sony/scalar/lib/ssdpdevice/ServerConf;->ssdpPort:I

    .line 4
    return-void
.end method
